#[cfg(any(unix, windows))]
mod native;

#[cfg(any(unix, windows))]
fn main() {
    native::main();
}

// The browser starts the wasm-bindgen library from JavaScript.
#[cfg(target_arch = "wasm32")]
fn main() {}
