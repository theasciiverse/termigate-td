//! The few console calls the game needs, declared here so that Windows adds no
//! dependency.

use std::ffi::c_void;
use std::time::Duration;

type Handle = *mut c_void;

const STD_INPUT_HANDLE: u32 = -10i32 as u32;
const STD_OUTPUT_HANDLE: u32 = -11i32 as u32;
const ENABLE_EXTENDED_FLAGS: u32 = 0x0080;
const ENABLE_VIRTUAL_TERMINAL_INPUT: u32 = 0x0200;
const ENABLE_PROCESSED_OUTPUT: u32 = 0x0001;
const ENABLE_VIRTUAL_TERMINAL_PROCESSING: u32 = 0x0004;
const DISABLE_NEWLINE_AUTO_RETURN: u32 = 0x0008;
const UTF8: u32 = 65001;
const KEY_EVENT: u16 = 1;

/// `INPUT_RECORD` with the fields of its key event; other events are skipped.
#[repr(C)]
#[derive(Clone, Copy, Default)]
struct InputRecord {
    event_type: u16,
    _pad: u16,
    key_down: i32,
    repeat: u16,
    _key_code: u16,
    _scan_code: u16,
    unit: u16,
    _control: u32,
}

#[repr(C)]
#[derive(Default)]
struct ScreenBufferInfo {
    _size: [i16; 2],
    _cursor: [i16; 2],
    _attributes: u16,
    /// Left, top, right, bottom, all inside the window.
    window: [i16; 4],
    _max_size: [i16; 2],
}

#[link(name = "kernel32")]
extern "system" {
    fn GetStdHandle(which: u32) -> Handle;
    fn GetConsoleMode(console: Handle, mode: *mut u32) -> i32;
    fn SetConsoleMode(console: Handle, mode: u32) -> i32;
    fn GetConsoleOutputCP() -> u32;
    fn SetConsoleOutputCP(code_page: u32) -> i32;
    fn GetConsoleScreenBufferInfo(console: Handle, info: *mut ScreenBufferInfo) -> i32;
    fn GetNumberOfConsoleInputEvents(console: Handle, count: *mut u32) -> i32;
    fn ReadConsoleInputW(
        console: Handle,
        records: *mut InputRecord,
        length: u32,
        read: *mut u32,
    ) -> i32;
    fn WaitForSingleObject(handle: Handle, milliseconds: u32) -> u32;
}

#[link(name = "winmm")]
extern "system" {
    fn timeBeginPeriod(milliseconds: u32) -> u32;
    fn timeEndPeriod(milliseconds: u32) -> u32;
}

pub struct RawMode {
    input: u32,
    output: u32,
    code_page: u32,
}

impl RawMode {
    pub fn enter() -> Option<Self> {
        unsafe {
            let (stdin, stdout) = (
                GetStdHandle(STD_INPUT_HANDLE),
                GetStdHandle(STD_OUTPUT_HANDLE),
            );
            let mut old = Self {
                input: 0,
                output: 0,
                code_page: GetConsoleOutputCP(),
            };
            if GetConsoleMode(stdin, &mut old.input) == 0
                || GetConsoleMode(stdout, &mut old.output) == 0
            {
                return None;
            }
            // Without quick edit, which would take the mouse for itself.
            let input = ENABLE_EXTENDED_FLAGS | ENABLE_VIRTUAL_TERMINAL_INPUT;
            let output = old.output
                | ENABLE_PROCESSED_OUTPUT
                | ENABLE_VIRTUAL_TERMINAL_PROCESSING
                | DISABLE_NEWLINE_AUTO_RETURN;
            if SetConsoleMode(stdin, input) == 0 {
                return None;
            }
            if SetConsoleMode(stdout, output) == 0 {
                SetConsoleMode(stdin, old.input);
                return None;
            }
            SetConsoleOutputCP(UTF8);
            // Waits are 15 ms coarse otherwise, too much for 60 frames a second.
            timeBeginPeriod(1);
            Some(old)
        }
    }
}

impl Drop for RawMode {
    fn drop(&mut self) {
        unsafe {
            timeEndPeriod(1);
            SetConsoleOutputCP(self.code_page);
            SetConsoleMode(GetStdHandle(STD_OUTPUT_HANDLE), self.output);
            // An old mode without the flag would not bring quick edit back.
            SetConsoleMode(
                GetStdHandle(STD_INPUT_HANDLE),
                self.input | ENABLE_EXTENDED_FLAGS,
            );
        }
    }
}

/// Non-blocking read from the console. Returns bytes read (0 if none available).
pub fn read_stdin_nonblock(buf: &mut [u8]) -> usize {
    let mut len = 0;
    let mut high = None;
    unsafe {
        let stdin = GetStdHandle(STD_INPUT_HANDLE);
        // One event at a time, so that nothing read has to be left over.
        while len + 4 <= buf.len() {
            let mut count = 0;
            if GetNumberOfConsoleInputEvents(stdin, &mut count) == 0 || count == 0 {
                break;
            }
            let mut record = InputRecord::default();
            if ReadConsoleInputW(stdin, &mut record, 1, &mut count) == 0 || count == 0 {
                break;
            }
            if record.event_type != KEY_EVENT || record.key_down == 0 || record.unit == 0 {
                continue;
            }
            let pair = [high.take().unwrap_or(record.unit), record.unit];
            let units = if pair[0] == pair[1] {
                &pair[1..]
            } else {
                &pair[..]
            };
            match char::decode_utf16(units.iter().copied()).next() {
                Some(Ok(c)) => {
                    for _ in 0..record.repeat.max(1) {
                        if len + 4 <= buf.len() {
                            len += c.encode_utf8(&mut buf[len..]).len();
                        }
                    }
                }
                _ if (0xD800..0xDC00).contains(&record.unit) => high = Some(record.unit),
                _ => {}
            }
        }
    }
    len
}

/// Sleep up to `dur`, waking early if the console has input.
pub fn sleep_or_input(dur: Duration) {
    let milliseconds = dur.as_millis().min(1000) as u32;
    unsafe {
        WaitForSingleObject(GetStdHandle(STD_INPUT_HANDLE), milliseconds);
    }
}

pub fn window_size() -> Option<(usize, usize)> {
    let mut info = ScreenBufferInfo::default();
    unsafe {
        if GetConsoleScreenBufferInfo(GetStdHandle(STD_OUTPUT_HANDLE), &mut info) == 0 {
            return None;
        }
    }
    let [left, top, right, bottom] = info.window.map(i32::from);
    let (cols, rows) = (right - left + 1, bottom - top + 1);
    (cols > 0 && rows > 0).then_some((cols as usize, rows as usize))
}
