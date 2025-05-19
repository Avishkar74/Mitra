/**
 * Web Speech API Service
 * This service provides an interface to the browser's Web Speech API
 * for speech recognition and synthesis.
 */

class WebSpeechService {
  constructor() {
    this._initSpeechRecognition();
    this._initSpeechSynthesis();
    
    this.recognizing = false;
    this.onResult = null;
    this.onError = null;
    this.onEnd = null;
    this.onStart = null;
    this.continuous = false;
  }
  
  /**
   * Initialize Speech Recognition
   * @private
   */
  _initSpeechRecognition() {
    // Check if browser supports speech recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      console.error("This browser doesn't support speech recognition");
      this.recognitionSupported = false;
      return;
    }
    
    this.recognitionSupported = true;
    this.recognition = new SpeechRecognition();
    this.recognition.continuous = false;
    this.recognition.interimResults = true;
    this.recognition.lang = 'en-US';
    
    // Set up event handlers
    this.recognition.onresult = (event) => {
      const result = {
        transcript: '',
        confidence: 0,
        isFinal: false
      };
      
      // Get the latest result
      for (let i = event.resultIndex; i < event.results.length; i++) {
        result.transcript += event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          result.isFinal = true;
          result.confidence = event.results[i][0].confidence;
        }
      }
      
      if (this.onResult) {
        this.onResult(result);
      }
      
      // If this is a final result and we're not in continuous mode, stop recognition
      if (result.isFinal && !this.continuous) {
        this.stopRecognition();
      }
    };
    
    this.recognition.onerror = (event) => {
      console.error('Recognition error:', event.error);
      if (this.onError) {
        this.onError(event);
      }
    };
    
    this.recognition.onend = () => {
      this.recognizing = false;
      if (this.onEnd) {
        this.onEnd();
      }
    };
    
    this.recognition.onstart = () => {
      this.recognizing = true;
      if (this.onStart) {
        this.onStart();
      }
    };
  }
  
  /**
   * Initialize Speech Synthesis
   * @private
   */
  _initSpeechSynthesis() {
    if (!('speechSynthesis' in window)) {
      console.error("This browser doesn't support speech synthesis");
      this.synthesisSupported = false;
      return;
    }
    
    this.synthesisSupported = true;
    this.synthesis = window.speechSynthesis;
    this.voices = [];
    
    // Load voices
    this.loadVoices();
    
    // Some browsers need to wait for the voiceschanged event
    if (speechSynthesis.addEventListener) {
      speechSynthesis.addEventListener('voiceschanged', () => {
        this.loadVoices();
      });
    }
  }
  
  /**
   * Load available voices and sync with backend
   */
  loadVoices() {
    this.voices = this.synthesis.getVoices();
    
    // Sync voices with the backend
    this.syncVoicesWithBackend();
    
    return this.voices;
  }
  
  /**
   * Sync available voices with the backend
   */
  async syncVoicesWithBackend() {
    try {
      const voicesToSend = this.voices.map(voice => ({
        name: voice.name,
        lang: voice.lang,
        voiceURI: voice.voiceURI,
        localService: voice.localService,
        default: voice.default
      }));
      
      const response = await fetch('/web-speech/voices/update', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ voices: voicesToSend })
      });
      
      if (!response.ok) {
        console.error('Failed to sync voices with backend:', await response.text());
      }
    } catch (error) {
      console.error('Error syncing voices with backend:', error);
    }
  }
  
  /**
   * Start speech recognition
   * @param {Object} options - Recognition options
   * @param {string} options.lang - Language code (e.g., 'en-US')
   * @param {boolean} options.continuous - Whether to continuously recognize
   * @param {Function} options.onResult - Callback for recognition results
   * @param {Function} options.onError - Callback for recognition errors
   * @param {Function} options.onEnd - Callback for recognition end
   * @param {Function} options.onStart - Callback for recognition start
   */
  startRecognition(options = {}) {
    if (!this.recognitionSupported) {
      console.error('Speech recognition is not supported in this browser');
      if (options.onError) {
        options.onError({ error: 'not-supported', message: 'Speech recognition is not supported' });
      }
      return false;
    }
    
    if (this.recognizing) {
      this.stopRecognition();
    }
    
    // Apply options
    this.recognition.lang = options.lang || 'en-US';
    this.recognition.continuous = !!options.continuous;
    this.continuous = !!options.continuous;
    
    // Set callbacks
    this.onResult = options.onResult || null;
    this.onError = options.onError || null;
    this.onEnd = options.onEnd || null;
    this.onStart = options.onStart || null;
    
    // Start recognition
    try {
      this.recognition.start();
      return true;
    } catch (error) {
      console.error('Error starting recognition:', error);
      if (this.onError) {
        this.onError({ error: 'start-failed', message: error.message });
      }
      return false;
    }
  }
  
  /**
   * Stop speech recognition
   */
  stopRecognition() {
    if (this.recognizing) {
      try {
        this.recognition.stop();
      } catch (error) {
        console.error('Error stopping recognition:', error);
      }
    }
  }
  
  /**
   * Speak text
   * @param {Object} options - Synthesis options
   * @param {string} options.text - Text to speak
   * @param {string} options.lang - Language code (e.g., 'en-US')
   * @param {string} options.voiceName - Name of the voice to use
   * @param {number} options.rate - Speaking rate (0.1 to 10)
   * @param {number} options.pitch - Voice pitch (0 to 2)
   * @param {number} options.volume - Voice volume (0 to 1)
   * @returns {Promise} - Promise that resolves when speech is complete or rejects on error
   */
  speak(options = {}) {
    return new Promise((resolve, reject) => {
      if (!this.synthesisSupported) {
        reject(new Error('Speech synthesis is not supported in this browser'));
        return;
      }
      
      const text = options.text || '';
      if (!text) {
        reject(new Error('No text provided for speech synthesis'));
        return;
      }
      
      // Cancel any current speech
      this.synthesis.cancel();
      
      // Create utterance
      const utterance = new SpeechSynthesisUtterance(text);
      
      // Set options
      utterance.lang = options.lang || 'en-US';
      utterance.rate = options.rate !== undefined ? options.rate : 1;
      utterance.pitch = options.pitch !== undefined ? options.pitch : 1;
      utterance.volume = options.volume !== undefined ? options.volume : 1;
      
      // Find the requested voice
      if (options.voiceName && this.voices.length > 0) {
        const voice = this.voices.find(v => v.name === options.voiceName);
        if (voice) {
          utterance.voice = voice;
        }
      }
      
      // Set event handlers
      utterance.onend = () => {
        resolve();
      };
      
      utterance.onerror = (event) => {
        reject(new Error(`Speech synthesis error: ${event.error}`));
      };
      
      // Speak
      this.synthesis.speak(utterance);
      
      // Optionally sync with backend (useful for logging or tracking)
      this._syncSpeechWithBackend(options);
    });
  }
  
  /**
   * Sync speech request with backend
   * @private
   */
  async _syncSpeechWithBackend(options) {
    try {
      const response = await fetch('/web-speech/synthesis', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          text: options.text,
          language: options.lang || 'en-US',
          voice: options.voiceName,
          rate: options.rate || 1,
          pitch: options.pitch || 1,
          volume: options.volume || 1
        })
      });
      
      if (!response.ok) {
        console.error('Failed to sync speech with backend:', await response.text());
      }
    } catch (error) {
      console.error('Error syncing speech with backend:', error);
    }
  }
  
  /**
   * Sync recognition result with backend
   * @param {Object} result - Recognition result
   */
  async syncRecognitionResult(result) {
    try {
      const response = await fetch('/web-speech/recognition/result', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(result)
      });
      
      if (!response.ok) {
        console.error('Failed to sync recognition result with backend:', await response.text());
        return null;
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error syncing recognition result with backend:', error);
      return null;
    }
  }
}

// Create a singleton instance
const webSpeechService = new WebSpeechService();
export default webSpeechService;
