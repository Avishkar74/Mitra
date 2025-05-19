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

export const useWebSpeech: () => WebSpeechHook;
export default useWebSpeech;
