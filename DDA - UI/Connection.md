# Connecting the UI to GenieX over SSH

The browser cannot make an SSH connection directly. Keep SSH credentials on a trusted Python backend and use this request path:

```text
Browser UI --HTTP(S)--> Python API --SSH--> GenieX harness
```

In this project, `HARNESS_PATH` in `js/app.js` is the browser-to-Python API route (`/api/prompt`). It is not the SSH host or path. The Python API should accept the prompt as JSON, pass it to GenieX, and return a JSON response to the browser.

## Local stand-in

`server.py` provides a local-only mock endpoint for UI development. Start it from the project directory with:

```sh
python3 server.py
```

Then open `http://127.0.0.1:8000`. A valid prompt receives a placeholder message; it is not sent to GenieX. Stop the server with Ctrl+C.

## GenieX command-line harness

When GenieX connection details are available, replace the mock response with an SSH call. The Python API should log in to the Linux system and invoke one fixed GenieX command. Prefer the system OpenSSH client and a host alias from the backend user's SSH configuration. The backend must use non-interactive authentication, such as a key managed by `ssh-agent`.

Pass the prompt as input data (preferably standard input if the harness supports it), not as part of the remote command string. Capture the harness response from standard output, handle errors from standard error, and set a timeout. The exact invocation and input/output format depend on the GenieX harness.

## Security requirements

- Keep SSH keys and configuration on the backend host, never in `app.js`, the web page, or this repository.
- Verify GenieX's SSH host key. Do not disable host-key checking.
- Use a dedicated, least-privilege Linux account and restrict it to the required command.
- Treat prompts as untrusted data. Do not concatenate them into shell commands.
- Enforce input and response size limits and set connection and request timeouts on the backend.
- Use HTTPS between the browser and Python API when they are not on the same trusted machine. Configure CORS only for the UI origin if they are separate.

To implement the connection, obtain the SSH host or configured alias, Linux username, absolute GenieX command, and the harness's input and output format. Do not put private keys or passwords in the UI or share them in source files.