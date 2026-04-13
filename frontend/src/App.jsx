import { useState, useEffect, useRef } from 'react'

function App() {
  const [audioLibrary, setAudioLibrary] = useState([])
  const [currentAudio, setCurrentAudio] = useState(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [position, setPosition] = useState(0)
  const [duration, setDuration] = useState(0)
  const [searchQuery, setSearchQuery] = useState('')
  const [bookmarks, setBookmarks] = useState([])
  const [sleepTimer, setSleepTimer] = useState(0)
  const [isListening, setIsListening] = useState(false)
  const [announcement, setAnnouncement] = useState('')
  const audioRef = useRef(null)
  const sleepTimerRef = useRef(null)

  useEffect(() => {
    fetchAudioLibrary()
    loadPlaybackState()
    loadBookmarks()
  }, [])

  const speak = (text) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel()
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.rate = 1
      utterance.pitch = 1
      window.speechSynthesis.speak(utterance)
    }
    announce(text)
  }

  const announce = (text) => {
    setAnnouncement(text)
    setTimeout(() => setAnnouncement(''), 1000)
  }

  const fetchAudioLibrary = async () => {
    try {
      const res = await fetch('/api/audio')
      const data = await res.json()
      setAudioLibrary(data)
    } catch (e) { console.error(e) }
  }

  const loadPlaybackState = async () => {
    try {
      const res = await fetch('/api/playback')
      const state = await res.json()
      if (state.audio_id) {
        const audioRes = await fetch(`/api/audio/${state.audio_id}`)
        const audio = await audioRes.json()
        setCurrentAudio(audio)
        setPosition(state.position)
      }
    } catch (e) { console.error(e) }
  }

  const loadBookmarks = async () => {
    try {
      const res = await fetch('/api/bookmarks')
      const data = await res.json()
      setBookmarks(data)
    } catch (e) { console.error(e) }
  }

  const playAudio = (audio) => {
    if (audioRef.current) {
      audioRef.current.pause()
    }
    setCurrentAudio(audio)
    setPosition(0)
    setIsPlaying(true)
    speak(`Playing ${audio.title}`)
    savePlaybackState(audio.id, 0)
  }

  const togglePlay = () => {
    if (!audioRef.current) return
    if (isPlaying) {
      audioRef.current.pause()
      speak('Paused')
    } else {
      audioRef.current.play()
      speak('Playing')
    }
    setIsPlaying(!isPlaying)
  }

  const handleTimeUpdate = () => {
    if (audioRef.current) {
      setPosition(audioRef.current.currentTime)
      if (Math.floor(audioRef.current.currentTime) % 10 === 0) {
        savePlaybackState(currentAudio.id, audioRef.current.currentTime)
      }
    }
  }

  const handleLoadedMetadata = () => {
    if (audioRef.current) {
      setDuration(audioRef.current.duration)
      if (position > 0) {
        audioRef.current.currentTime = position
      }
    }
  }

  const savePlaybackState = async (audioId, pos) => {
    try {
      await fetch('/api/playback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ audio_id: audioId, position: pos })
      })
    } catch (e) { console.error(e) }
  }

  const skipBack = () => {
    if (audioRef.current) {
      audioRef.current.currentTime = Math.max(0, audioRef.current.currentTime - 10)
      speak('Skipped back 10 seconds')
    }
  }

  const skipForward = () => {
    if (audioRef.current) {
      audioRef.current.currentTime = Math.min(duration, audioRef.current.currentTime + 10)
      speak('Skipped forward 10 seconds')
    }
  }

  const changeSpeed = () => {
    if (audioRef.current) {
      const speeds = [0.5, 0.75, 1, 1.25, 1.5, 2]
      const currentIndex = speeds.indexOf(audioRef.current.playbackRate)
      const nextIndex = (currentIndex + 1) % speeds.length
      audioRef.current.playbackRate = speeds[nextIndex]
      speak(`Speed ${speeds[nextIndex]}x`)
    }
  }

  const addBookmark = async () => {
    if (!currentAudio) return
    try {
      await fetch('/api/bookmarks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ audio_id: currentAudio.id, position, label: `Bookmark at ${formatTime(position)}` })
      })
      speak('Bookmark added')
      loadBookmarks()
    } catch (e) { console.error(e) }
  }

  const goToBookmark = (bookmark) => {
    if (audioRef.current) {
      audioRef.current.currentTime = bookmark.position
      setPosition(bookmark.position)
      speak(`Jumped to ${bookmark.label}`)
    }
  }

  const setSleepTimerHandler = (minutes) => {
    setSleepTimer(minutes)
    if (sleepTimerRef.current) clearTimeout(sleepTimerRef.current)
    if (minutes > 0) {
      speak(`Sleep timer set for ${minutes} minutes`)
      sleepTimerRef.current = setTimeout(() => {
        if (audioRef.current) {
          audioRef.current.pause()
          setIsPlaying(false)
        }
        speak('Sleep timer ended. Sweet dreams.')
        setSleepTimer(0)
      }, minutes * 60 * 1000)
    } else {
      speak('Sleep timer cancelled')
    }
  }

  const startVoiceRecognition = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      speak('Voice recognition not supported. Use the search box.')
      return
    }
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    const recognition = new SpeechRecognition()
    recognition.continuous = false
    recognition.interimResults = false
    setIsListening(true)
    speak('Listening')

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript.toLowerCase()
      handleVoiceCommand(transcript)
      setIsListening(false)
    }

    recognition.onerror = () => setIsListening(false)
    recognition.onend = () => setIsListening(false)
    recognition.start()
  }

  const handleVoiceCommand = (cmd) => {
    if (cmd.includes('play') || cmd.includes('listen')) {
      const found = audioLibrary.find(a => a.title.toLowerCase().includes(cmd.replace('play', '').replace('listen', '').trim()))
      if (found) playAudio(found)
      else speak('Audio not found')
    } else if (cmd.includes('pause') || cmd.includes('stop')) {
      if (audioRef.current) audioRef.current.pause()
      setIsPlaying(false)
      speak('Paused')
    } else if (cmd.includes('resume') || cmd.includes('continue')) {
      if (audioRef.current) audioRef.current.play()
      setIsPlaying(true)
      speak('Resuming')
    } else if (cmd.includes('bookmark')) {
      addBookmark()
    } else if (cmd.includes('sleep') || cmd.includes('timer')) {
      const mins = parseInt(cmd.match(/\d+/)?.[0] || '30')
      setSleepTimerHandler(mins)
    } else if (cmd.includes('search')) {
      setSearchQuery(cmd.replace('search', '').trim())
      speak(`Searching for ${cmd.replace('search', '').trim()}`)
    } else {
      speak('Command not recognized')
    }
  }

  const formatTime = (s) => {
    const mins = Math.floor(s / 60)
    const secs = Math.floor(s % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const addSampleAudio = async () => {
    await fetch('/api/audio', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: "Psalm 23 - NKJV Audio",
        source: "sample",
        source_url: null,
        audio_url: "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        duration: 180
      })
    })
    fetchAudioLibrary()
    speak('Sample audio added')
  }

  const [urlInput, setUrlInput] = useState('')
  const [isAddingUrl, setIsAddingUrl] = useState(false)

  const addFromUrl = async () => {
    if (!urlInput.trim()) return
    setIsAddingUrl(true)
    try {
      const res = await fetch('/api/audio/from-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: urlInput })
      })
      const data = await res.json()
      if (data.status === 'added') {
        speak(`Added ${data.title || 'audio from URL'}`)
        fetchAudioLibrary()
        setUrlInput('')
      } else {
        speak('Failed to add audio')
      }
    } catch (e) {
      speak('Error adding audio')
    }
    setIsAddingUrl(false)
  }

  const filteredAudio = audioLibrary.filter(a => a.title.toLowerCase().includes(searchQuery.toLowerCase()))

  return (
    <div className="container">
      <div aria-live="polite" aria-atomic="true" className="a11y-sr-only">{announcement}</div>
      
      <header className="header">
        <h1>📖 Bible Voice Assistant</h1>
        <p>Your free audio Bible companion</p>
        <span className="free-badge">100% Free - No Donations</span>
      </header>

      {currentAudio && (
        <div className="player" role="region" aria-label="Audio player">
          <audio
            ref={audioRef}
            src={currentAudio.audio_url}
            onTimeUpdate={handleTimeUpdate}
            onLoadedMetadata={handleLoadedMetadata}
            onEnded={() => { setIsPlaying(false); speak('Finished') }}
            autoPlay={isPlaying}
          />
          <div className="now-playing">
            <h2>{currentAudio.title}</h2>
            <span className="source">{currentAudio.source}</span>
          </div>
          <div className="progress-bar" role="progressbar" aria-valuenow={position} aria-valuemin={0} aria-valuemax={duration}>
            <div className="progress-fill" style={{ width: `${(position / duration) * 100 || 0}%` }} />
          </div>
          <div className="time-display">
            <span>{formatTime(position)}</span>
            <span>{formatTime(duration)}</span>
          </div>
          <div className="controls">
            <button onClick={skipBack} aria-label="Skip back 10 seconds">⏪ -10s</button>
            <button onClick={togglePlay} aria-label={isPlaying ? 'Pause' : 'Play'}>{isPlaying ? '⏸️ Pause' : '▶️ Play'}</button>
            <button onClick={skipForward} aria-label="Skip forward 10 seconds">+10s ⏩</button>
            <button className="secondary" onClick={changeSpeed} aria-label="Change speed">1x</button>
          </div>
          <div className="sleep-timer">
            <label htmlFor="sleep-select">Sleep Timer:</label>
            <select id="sleep-select" value={sleepTimer} onChange={(e) => setSleepTimerHandler(Number(e.target.value))}>
              <option value={0}>Off</option>
              <option value={10}>10 min</option>
              <option value={20}>20 min</option>
              <option value={30}>30 min</option>
              <option value={60}>60 min</option>
            </select>
            <button className="secondary" onClick={addBookmark} aria-label="Add bookmark">🔖 Bookmark</button>
          </div>
        </div>
      )}

      <div className="library">
        <h3>📚 Your Audio Library</h3>
        <input
          type="search"
          className="search-box"
          placeholder="Search your audio... (or use voice)"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          aria-label="Search audio library"
        />
        {filteredAudio.length === 0 && (
          <p style={{textAlign: 'center', color: '#888', padding: '20px'}}>
            No audio yet. Add some to get started!
          </p>
        )}
        <ul className="audio-list" role="list">
          {filteredAudio.map(audio => (
            <li
              key={audio.id}
              className={`audio-item ${currentAudio?.id === audio.id ? 'playing' : ''}`}
              onClick={() => playAudio(audio)}
              role="button"
              tabIndex={0}
              onKeyPress={(e) => e.key === 'Enter' && playAudio(audio)}
              aria-label={`Play ${audio.title}`}
            >
              <div style={{width: 50, height: 50, background: '#4f46e5', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.5rem'}}>🎵</div>
              <div className="info">
                <div className="title">{audio.title}</div>
                <div className="meta">{audio.source}</div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      {bookmarks.length > 0 && (
        <div className="bookmarks">
          <h4>🔖 Your Bookmarks</h4>
          {bookmarks.map(b => (
            <span key={b.id} className="bookmark-tag" onClick={() => goToBookmark(b)} role="button" tabIndex={0} onKeyPress={(e) => e.key === 'Enter' && goToBookmark(b)}>
              {b.label}
            </span>
          ))}
        </div>
      )}

      <button className={`voice-btn ${isListening ? 'listening' : ''}`} onClick={startVoiceRecognition} aria-label="Start voice command">
        {isListening ? '🎤 Listening...' : '🎤 Voice Command'}
      </button>

      <div className="add-audio" style={{marginTop: 30}}>
        <h3>➕ Add Audio</h3>
        <p style={{color: '#888', marginBottom: 15}}>Add audio from YouTube, SoundCloud, or direct URL</p>
        <div style={{display: 'flex', gap: 10, marginBottom: 10}}>
          <input
            type="url"
            placeholder="Paste YouTube, SoundCloud, or audio URL..."
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            style={{flex: 1, padding: 12, borderRadius: 8, background: '#1f2937', color: '#fff', border: '1px solid #374151'}}
            aria-label="Audio URL"
          />
          <button onClick={addFromUrl} disabled={isAddingUrl} style={{padding: '12px 20px', background: '#4ade80', color: '#000', border: 'none', borderRadius: 8, fontWeight: 'bold', cursor: 'pointer'}}>
            {isAddingUrl ? 'Adding...' : 'Add'}
          </button>
        </div>
        <button onClick={addSampleAudio} style={{background: '#374151', color: '#fff', border: 'none', padding: '10px 20px', borderRadius: 8, cursor: 'pointer'}}>Add Sample</button>
      </div>

      <footer style={{textAlign: 'center', marginTop: 40, padding: 20, color: '#666'}}>
        <p>📖 Faith comes by hearing, hearing by the word of God - Romans 10:17</p>
        <p style={{marginTop: 10}}>Free for all. No donations accepted.</p>
      </footer>
    </div>
  )
}

export default App