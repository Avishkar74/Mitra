import { useState, useEffect, useCallback, useRef } from 'react';
import webSpeechService from '../services/webSpeechService';

export interface Voice {
  name: string;
  lang: string;
  default: boolean;
  voiceURI: string;
  localService: boolean;
}

export interface WebSpeechHook {
  // Speech Recognition
  isListening: boolean;
  transcript: string;
  confidence: number;
  isFinal: boolean;
  error: string | null;
  supportsSpeechRecognition: boolean;
  
  // Speech Synthesis
  isSpeaking: boolean;
  supportsSpeechSynthesis: boolean;
  availableVoices: Voice[];
  selectedVoice: Voice | null;
  
  // Methods
  startListening: () => void;
  stopListening: () => void;
  resetTranscript: () => void;
  speak: (text: string, onEnd?: () => void) => void;
  stop: () => void;
  pause: () => void;
  resume: () => void;
  setVoice: (voice: Voice) => void;
}

declare global {
  interface Window {
    SpeechRecognition: typeof SpeechRecognition;
    webkitSpeechRecognition: typeof SpeechRecognition;
  }
}

export const useWebSpeech = (): WebSpeechHook => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [confidence, setConfidence] = useState(0);
  const [isFinal, setIsFinal] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const [availableVoices, setAvailableVoices] = useState<Voice[]>([]);
  const [selectedVoice, setSelectedVoice] = useState<Voice | null>(null);
  
  const recognitionRef = useRef<SpeechRecognition | null>(null);
  const synth = useRef<SpeechSynthesis>(window.speechSynthesis);
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  
  const [supportsSpeechRecognition, setSupportsSpeechRecognition] = useState(false);
  const [supportsSpeechSynthesis, setSupportsSpeechSynthesis] = useState(false);
  
  // Check for browser support
  useEffect(() => {
    setSupportsSpeechRecognition(
      'SpeechRecognition' in window || 
      'webkitSpeechRecognition' in window
    );
    
    setSupportsSpeechSynthesis('speechSynthesis' in window);
    
    if ('speechSynthesis' in window) {
      // Load available voices
      const loadVoices = () => {
        const voices = synth.current.getVoices();
        setAvailableVoices(voices);
        if (!selectedVoice && voices.length > 0) {
          setSelectedVoice(voices[0]);
        }
      };
      
      synth.current.onvoiceschanged = loadVoices;
      loadVoices();
    }
  }, []);
  
  const startListening = useCallback(() => {
    try {
      if (!supportsSpeechRecognition) {
        throw new Error('Speech recognition is not supported in this browser');
      }
      
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      
      recognitionRef.current.onstart = () => {
        setIsListening(true);
        setError(null);
      };
      
      recognitionRef.current.onresult = (event: SpeechRecognitionEvent) => {
        const current = event.resultIndex;
        const result = event.results[current];
        setTranscript(result[0].transcript);
        setConfidence(result[0].confidence);
        setIsFinal(result.isFinal);
      };
      
      recognitionRef.current.onerror = (event: SpeechRecognitionErrorEvent) => {
        setError(event.error);
        setIsListening(false);
      };
      
      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
      
      recognitionRef.current.start();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error starting speech recognition');
      setIsListening(false);
    }
  }, [supportsSpeechRecognition]);
  
  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
  }, []);
  
  const resetTranscript = useCallback(() => {
    setTranscript('');
    setConfidence(0);
    setIsFinal(false);
  }, []);
  
  const speak = useCallback((text: string, onEnd?: () => void) => {
    if (!supportsSpeechSynthesis) {
      setError('Speech synthesis is not supported in this browser');
      return;
    }
    
    if (isSpeaking) {
      synth.current.cancel();
    }
    
    const utterance = new SpeechSynthesisUtterance(text);
    if (selectedVoice) {
      utterance.voice = selectedVoice;
    }
    
    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => {
      setIsSpeaking(false);
      onEnd?.();
    };
    utterance.onerror = (event) => {
      setError('Error during speech synthesis');
      setIsSpeaking(false);
    };
    
    utteranceRef.current = utterance;
    synth.current.speak(utterance);
  }, [isSpeaking, selectedVoice, supportsSpeechSynthesis]);
  
  const stop = useCallback(() => {
    if (isSpeaking) {
      synth.current.cancel();
      setIsSpeaking(false);
    }
  }, [isSpeaking]);
  
  const pause = useCallback(() => {
    if (isSpeaking) {
      synth.current.pause();
    }
  }, [isSpeaking]);
  
  const resume = useCallback(() => {
    if (synth.current.paused) {
      synth.current.resume();
    }
  }, []);
  
  const setVoice = useCallback((voice: Voice) => {
    setSelectedVoice(voice);
  }, []);
  
  return {
    isListening,
    transcript,
    confidence,
    isFinal,
    error,
    supportsSpeechRecognition,
    isSpeaking,
    supportsSpeechSynthesis,
    availableVoices,
    selectedVoice,
    startListening,
    stopListening,
    resetTranscript,
    speak,
    stop,
    pause,
    resume,
    setVoice
  };
};

export default useWebSpeech;
