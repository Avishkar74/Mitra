import React, { useState, useEffect } from 'react';
import { useWebSpeech } from '../hooks/useWebSpeech';
import VoiceControlButton from '../components/features/VoiceControlButton';
import VoiceFeedback from '../components/features/VoiceFeedback';

interface RecognitionResult {
  text: string;
  timestamp: number;
}

/**
 * WebSpeechDemoPage Component
 * A demo page showcasing the Web Speech API functionality
 */
const WebSpeechDemoPage: React.FC = () => {
  const [results, setResults] = useState<RecognitionResult[]>([]);
  const [textToSpeak, setTextToSpeak] = useState<string>('');
  
  const handleTranscriptComplete = (transcript: string) => {
    setResults(prev => [
      ...prev,
      { text: transcript, timestamp: Date.now() }
    ]);
  };
  
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Web Speech API Demo</h1>
      
      <section className="mb-8 p-6 bg-gray-100 rounded-lg">
        <h2 className="text-xl font-semibold mb-4">Speech Recognition</h2>
        <div className="flex items-center gap-4 mb-4">
          <VoiceControlButton 
            onTranscriptComplete={handleTranscriptComplete}
            showTranscript={true}
          />
        </div>
        
        <div className="mt-4">
          <h3 className="text-lg font-medium mb-2">Recognition Results:</h3>
          <div className="bg-white p-4 rounded-md max-h-60 overflow-y-auto">
            {results.length === 0 ? (
              <p className="text-gray-500">No results yet. Start speaking to see results here.</p>
            ) : (
              results.map((result, index) => (
                <div key={index} className="mb-2 pb-2 border-b border-gray-100 last:border-0">
                  <p>{result.text}</p>
                  <span className="text-xs text-gray-500">
                    {new Date(result.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </section>
      
      <section className="mb-8 p-6 bg-blue-50 rounded-lg">
        <h2 className="text-xl font-semibold mb-4">Text to Speech</h2>
        <div className="mb-4">
          <label htmlFor="tts-input" className="block mb-2 font-medium">Text to speak:</label>
          <textarea
            id="tts-input"
            className="w-full p-2 border rounded-md"
            rows={3}
            value={textToSpeak}
            onChange={(e) => setTextToSpeak(e.target.value)}
            placeholder="Type text to be spoken here..."
          />
        </div>
        
        <div className="flex items-center gap-4">
          <VoiceFeedback text={textToSpeak} />
        </div>
      </section>
    </div>
  );
};

export default WebSpeechDemoPage;
