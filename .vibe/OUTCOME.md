The purpose of this project is to enable human users and ai coding agents to be able to interact with a running container, using tmux for session management, to run code. By default we will be running claude code cli, and allowing outside access to claude sessions by using this api. 
This project is complete when we have: 
- A docker image that can be run in Github Codespaces, or other Docker hosts
- A FastAPI that exposes the following endpoints: 
/ - GET - Status of container
/session - GET - Returns a list of all current tmux sessions
/session - POST - Creates a new session, user can pass session name as a body param, as well as the command to run on session start (e.g. claude)
/session/:name - GET - Returns the last 100 lines in the terminal by default, can configure number of lines to return
/session/:name - POST - Sends keys to tmux session, optional param to send "Return" key
- A connection to the FastAPI endpoints that integrates with tmux and the local shell
- New sessions should automatically run claude on start
- An environment variable that acts as the API key for accessing the FastAPI