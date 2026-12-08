What I want is simple. I add a film to my Plex Watchlist on my phone, and it shows up in my Downloads folder, named correctly, and in Plex, with no other step. Reelz is the movie downloader I built on my Mac to get there, and the first version made that harder than it should have been.

Right now it's a web page. I search for a movie, pick a release, and watch a progress bar refresh. A Library tab tracks what I've watched and syncs with Plex. When a download finishes, macOS tells me the movie is ready to watch. There's a chat tab too, running a small local model that knows what I own. A status pill goes green, amber or red, and a little supervisor checks the services every few seconds and restarts whatever fell over.

The status pill is part of what went wrong. Six requests sat at zero percent for about three weeks because the proxy timed out from inside the container. Radarr still called them downloading, and the pill ignored that piece by design, so everything looked green. I'd quietly stopped trusting it and started working around it. Earlier problems were smaller. The chat froze until we closed the stream when a reply finished, and I had Claude pull hardcoded credentials out into an env file.

The boring part is the Docker setup. A few services on pinned images all have to be healthy before the page lets me in. The fun part is the supervisor, which heals things on its own while I'm doing something else.

It runs under launchd, a Python server and one HTML file, with Docker underneath. The rework replaces the manual page with the Watchlist idea. The plan has a first step, a throwaway test of whether the new download container survives my Mac sleeping, and nothing else starts until I know the answer.
