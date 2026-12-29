# Open services in separate Google Chrome windows

Each service opens in its own full Google Chrome window with its own profile, and Home is a local web page in another. We don't embed services in an app of our own.

Embedding, for example with castLabs' Electron, would give more control. But each service has to accept such a browser, and can stop at any time. Google Chrome is the browser the services themselves list. Separate profiles let the launcher tell the windows apart and close one without touching the others.

The cost is more memory per service, which is why opening one closes the last unless it is set to keep playing. Home is served on a local address that the services' pages could also reach, so every request needs a secret made at start-up.
