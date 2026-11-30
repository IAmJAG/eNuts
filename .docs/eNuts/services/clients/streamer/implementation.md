# Implementation — streamer client

`streamStarter` receives `clientId` as the fifth positional argument from `ProcessHost._startProcess` and forwards it to `watcher`. `Streamer` stores the same string as `Client.identity`.
