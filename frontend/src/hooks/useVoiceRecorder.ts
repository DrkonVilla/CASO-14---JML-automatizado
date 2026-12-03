import { useState, useRef, useCallback, useEffect } from 'react';

export interface VoiceRecordingPayload {
  audioBase64: string;
  mimeType: string;
  fallbackTranscript?: string;
}

interface UseVoiceRecorderOptions {
  language: 'es' | 'en';
  onComplete: (payload: VoiceRecordingPayload) => void;
}

/**
 * Universal cross-browser voice recorder (works in Brave, Chrome, Edge, Firefox, Safari).
 * Captures real audio via MediaRecorder so Google Gemini multimodal transcribes & executes commands,
 * while optionally capturing Web Speech API transcript in the background without ever failing on Brave.
 */
export function useVoiceRecorder({ language, onComplete }: UseVoiceRecorderOptions) {
  const [isRecording, setIsRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<number | null>(null);
  const recognitionRef = useRef<any>(null);
  const transcriptRef = useRef<string>('');
  const onCompleteRef = useRef(onComplete);

  useEffect(() => {
    onCompleteRef.current = onComplete;
  }, [onComplete]);

  const cleanupTimersAndStream = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // Ignore browser speech stop errors
      }
      recognitionRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
  }, []);

  useEffect(() => {
    return () => {
      cleanupTimersAndStream();
    };
  }, [cleanupTimersAndStream]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    } else {
      cleanupTimersAndStream();
      setIsRecording(false);
    }
  }, [cleanupTimersAndStream]);

  const startRecording = useCallback(async () => {
    setError(null);
    transcriptRef.current = '';
    chunksRef.current = [];

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setError(
        language === 'en'
          ? 'Microphone access requires HTTPS and a modern browser.'
          : 'El acceso al micrófono requiere HTTPS y un navegador moderno.'
      );
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      const preferredTypes = [
        'audio/webm;codecs=opus',
        'audio/webm',
        'audio/ogg;codecs=opus',
        'audio/mp4'
      ];
      let chosenMime = '';
      if (typeof MediaRecorder !== 'undefined' && typeof MediaRecorder.isTypeSupported === 'function') {
        for (const t of preferredTypes) {
          if (MediaRecorder.isTypeSupported(t)) {
            chosenMime = t;
            break;
          }
        }
      }

      const recorder = chosenMime
        ? new MediaRecorder(stream, { mimeType: chosenMime })
        : new MediaRecorder(stream);

      recorder.ondataavailable = (ev: BlobEvent) => {
        if (ev.data && ev.data.size > 0) {
          chunksRef.current.push(ev.data);
        }
      };

      recorder.onstop = () => {
        const finalMime = recorder.mimeType || chosenMime || 'audio/webm';
        const blob = new Blob(chunksRef.current, { type: finalMime });
        const fallback = transcriptRef.current.trim() || undefined;
        cleanupTimersAndStream();
        setIsRecording(false);
        setSeconds(0);

        if (blob.size < 200 && !fallback) {
          setError(
            language === 'en'
              ? 'Recording was too short. Hold/speak for 1–3 seconds and click Stop.'
              : 'La grabación fue muy corta. Habla durante 1 a 3 segundos y luego pulsa Detener.'
          );
          return;
        }

        const reader = new FileReader();
        reader.onloadend = () => {
          const dataUrl = typeof reader.result === 'string' ? reader.result : '';
          const base64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl;
          onCompleteRef.current({
            audioBase64: base64,
            mimeType: finalMime,
            fallbackTranscript: fallback
          });
        };
        reader.readAsDataURL(blob);
      };

      mediaRecorderRef.current = recorder;
      recorder.start(250);
      setIsRecording(true);
      setSeconds(0);

      // Live timer + 15-second safety auto-stop
      timerRef.current = window.setInterval(() => {
        setSeconds((prev) => {
          if (prev + 1 >= 15) {
            if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
              mediaRecorderRef.current.stop();
            }
            return 15;
          }
          return prev + 1;
        });
      }, 1000);

      // Optional silent Web Speech API companion (never stops MediaRecorder if Brave blocks it)
      try {
        const SpeechRecognitionCtor =
          (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
        if (SpeechRecognitionCtor) {
          const rec = new SpeechRecognitionCtor();
          rec.lang = language === 'en' ? 'en-US' : 'es-ES';
          rec.interimResults = false;
          rec.continuous = true;
          rec.onresult = (event: any) => {
            const pieces: string[] = [];
            for (let i = 0; i < event.results.length; i++) {
              const part = event.results[i]?.[0]?.transcript;
              if (part) pieces.push(part);
            }
            if (pieces.length > 0) {
              transcriptRef.current = pieces.join(' ').trim();
            }
          };
          rec.onerror = () => {
            // Silently ignore Brave/Firefox SpeechRecognition network errors; MediaRecorder continues!
          };
          recognitionRef.current = rec;
          rec.start();
        }
      } catch {
        // Optional only
      }
    } catch (err: any) {
      cleanupTimersAndStream();
      setIsRecording(false);
      if (err?.name === 'NotAllowedError' || err?.name === 'PermissionDeniedError') {
        setError(
          language === 'en'
            ? 'Microphone permission denied. Allow microphone access in your browser address bar.'
            : 'Permiso de micrófono denegado. Habilita el micrófono en la barra de dirección del navegador.'
        );
      } else if (err?.name === 'NotFoundError') {
        setError(
          language === 'en'
            ? 'No microphone device detected on this computer.'
            : 'No se detectó ningún micrófono conectado en este equipo.'
        );
      } else {
        setError(
          language === 'en'
            ? `Could not start microphone: ${err?.message || 'unknown error'}`
            : `No se pudo iniciar el micrófono: ${err?.message || 'error desconocido'}`
        );
      }
    }
  }, [language, cleanupTimersAndStream]);

  const toggleRecording = useCallback(() => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  }, [isRecording, startRecording, stopRecording]);

  return {
    isRecording,
    seconds,
    error,
    clearError: () => setError(null),
    startRecording,
    stopRecording,
    toggleRecording
  };
}
