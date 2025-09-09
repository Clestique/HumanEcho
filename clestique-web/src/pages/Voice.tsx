import { useEffect, useRef, useState } from 'react'

export default function Voice() {
  const mediaStreamRef = useRef<MediaStream | null>(null)
  const recorderRef = useRef<MediaRecorder | null>(null)
  const [isRecording, setIsRecording] = useState(false)
  const [audioUrl, setAudioUrl] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    return () => {
      recorderRef.current?.stop()
      mediaStreamRef.current?.getTracks().forEach(t => t.stop())
    }
  }, [])

  async function startRecording() {
    setError(null)
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      mediaStreamRef.current = stream

      const mediaRecorder = new MediaRecorder(stream)
      recorderRef.current = mediaRecorder
      const chunks: BlobPart[] = []

      mediaRecorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunks.push(e.data)
      }
      mediaRecorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'audio/webm' })
        const url = URL.createObjectURL(blob)
        setAudioUrl(url)
      }

      mediaRecorder.start()
      setIsRecording(true)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Microphone access error')
    }
  }

  function stopRecording() {
    recorderRef.current?.stop()
    mediaStreamRef.current?.getTracks().forEach(t => t.stop())
    recorderRef.current = null
    mediaStreamRef.current = null
    setIsRecording(false)
  }

  return (
    <section>
      <h2 className="page-title">Voice Streaming (stub)</h2>
      <p className="muted">Capture mic audio locally. Replace with streaming later.</p>
      <div className="voice-controls">
        {!isRecording ? (
          <button onClick={startRecording}>Start Recording</button>
        ) : (
          <button onClick={stopRecording}>Stop Recording</button>
        )}
      </div>
      {error && <div className="error">{error}</div>}
      {audioUrl && (
        <div className="audio-preview">
          <audio controls src={audioUrl} />
        </div>
      )}
    </section>
  )
}


