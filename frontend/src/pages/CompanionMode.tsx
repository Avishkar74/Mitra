import { useState, useCallback, useRef } from 'react';
import CodeEditor from '../components/features/CodeEditor';
import AIAvatar from '../components/features/AIAvatar';
import AIFeedback from '../components/features/AIFeedback';
import VoiceControlButton from '../components/features/VoiceControlButton';
import VoiceFeedback from '../components/features/VoiceFeedback';
import type { VoiceFeedbackMethods } from '../components/features/VoiceFeedback';
import voiceCommandService from '../services/voiceCommandService';
import type { CodingQuestion } from '../types/questions';

const CompanionMode = () => {
  // State for code editor
  const [currentCode, setCurrentCode] = useState<string>('// Write your code here');
  const [currentLanguage, setCurrentLanguage] = useState<'javascript' | 'python' | 'cpp'>('javascript');
  
  // Message state
  const [userMessage, setUserMessage] = useState<string>('');
  
  // Feedback state
  type FeedbackItem = {
    type: 'ai' | 'user';
    message: string;
    timestamp: number;
    id?: string;
  };
  
  const [feedback, setFeedback] = useState<FeedbackItem[]>([{
    type: 'ai',
    message: "I'll help you solve this problem. Let me know when you start coding!",
    timestamp: Date.now()
  }]);
  
  // UI state
  const [isThinking, setIsThinking] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(true);
  
  // Refs for voice control
  const lastSpokenMessageRef = useRef<string>('');
  const voiceFeedbackRef = useRef<VoiceFeedbackMethods>(null);
  
  // Process voice commands
  const handleVoiceCommand = useCallback((transcript: string) => {
    // First check for commands
    const commandResult = voiceCommandService.processSpeechCommand(transcript);
    if (commandResult) {
      switch (commandResult.action) {
        case 'RUN_CODE':
          // Handle running code
          break;
        case 'SUBMIT_CODE':
          // Handle submitting code
          break;
        case 'RESET_CODE':
          setCurrentCode('// Write your code here');
          break;
        case 'CLEAR_CODE':
          setCurrentCode('');
          break;
        case 'CHANGE_LANGUAGE_JAVASCRIPT':
          setCurrentLanguage('javascript');
          break;
        case 'CHANGE_LANGUAGE_PYTHON':
          setCurrentLanguage('python');
          break;
        case 'CHANGE_LANGUAGE_CPP':
          setCurrentLanguage('cpp');
          break;
        case 'STOP_SPEAKING':
          if (voiceFeedbackRef.current) {
            voiceFeedbackRef.current.stop();
          }
          break;
        case 'SPEAK_RESPONSE':
          const lastMessage = feedback[feedback.length - 1];
          if (lastMessage && lastMessage.type === 'ai') {
            lastSpokenMessageRef.current = lastMessage.message;
          }
          break;
        case 'MUTE_VOICE':
          setAutoSpeak(false);
          break;
        case 'UNMUTE_VOICE':
          setAutoSpeak(true);
          break;
        default:
          // If it's an AI-related command, treat it as a query
          if (commandResult.category === 'ai') {
            const aiQuery = commandResult.parameters || commandResult.command;
            handleVoiceQuery(aiQuery);
          }
      }
      return true;
    }
    
    // Then check for queries
    const queryResult = voiceCommandService.processSpeechQuery(transcript);
    if (queryResult) {
      handleVoiceQuery(queryResult.text);
      return true;
    }
    
    return false;
  }, [feedback, currentCode, currentLanguage]);
  
  // Handle voice query
  const handleVoiceQuery = useCallback(async (query: string) => {
    setUserMessage(query);
    await sendMessage(query);
  }, []);
  
  // Handle transcript from speech recognition
  const handleVoiceTranscript = (transcript: string) => {
    // Update the message input field with the transcript
    setUserMessage(transcript);
  };
  
  // Handle complete voice transcripts
  const handleVoiceTranscriptComplete = (transcript: string) => {
    // First try to process as a command
    const wasCommand = handleVoiceCommand(transcript);
    if (!wasCommand) {
      // If not a command, update the message input
      setUserMessage(transcript);
      // Optionally auto-send messages
      // sendMessage(transcript);
    }
  };
  
  // Send message to AI
  const sendMessage = async (messageText: string = userMessage) => {
    if (!messageText.trim()) return;
    
    // Add the user message to the feedback
    setFeedback(prev => [
      ...prev, 
      {
        type: 'user',
        message: messageText,
        timestamp: Date.now()
      }
    ]);
    
    // Set thinking state
    setIsThinking(true);
    
    try {
      // Here you would actually send the message to your AI backend
      // For now, we'll simulate a response
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const aiResponse = `I received your message: "${messageText}"`;
      
      setFeedback(prev => [
        ...prev,
        {
          type: 'ai',
          message: aiResponse,
          timestamp: Date.now()
        }
      ]);
      
      // Store this as the last spoken message
      lastSpokenMessageRef.current = aiResponse;
      
    } catch (error) {
      console.error('Error sending message:', error);
      setFeedback(prev => [
        ...prev,
        {
          type: 'ai',
          message: 'Sorry, I encountered an error. Please try again.',
          timestamp: Date.now()
        }
      ]);
    } finally {
      setIsThinking(false);
      setUserMessage('');
    }
  };
  
  // Mock question - in real app this would come from props or API
  const mockQuestion: CodingQuestion = {
    id: 1,
    title: 'Two Sum',
    description: 'Given an array of integers numbers and an integer target, return indices of the two numbers such that they add up to target.',
    difficulty: 'easy',
    category: 'Arrays & Hashing',
    constraints: [
      '2 ≤ numbers.length ≤ 10⁴',
      '-10⁹ ≤ numbers[i] ≤ 10⁹',
      'Only one valid answer exists'
    ],
    examples: [
      {
        input: 'numbers = [2,7,11,15], target = 9',
        output: '[0,1]',
        explanation: 'Because numbers[0] + numbers[1] = 2 + 7 = 9'
      }
    ],
    testCases: [
      {
        input: 'numbers = [2,7,11,15], target = 9',
        output: '[0,1]',
        explanation: 'numbers[0] + numbers[1] = 2 + 7 = 9'
      },
      {
        input: 'numbers = [3,2,4], target = 6',
        output: '[1,2]',
        explanation: 'numbers[1] + numbers[2] = 2 + 4 = 6'
      }
    ],
    solutionTemplate: {
      javascript: 'function twoSum(numbers, target) {\n    // Write your code here\n\n}',
      python: 'def two_sum(numbers, target):\n    # Write your code here\n    pass\n',
      cpp: 'vector<int> twoSum(vector<int>& numbers, int target) {\n    // Write your code here\n\n}',
      java: 'public int[] twoSum(int[] numbers, int target) {\n    // Write your code here\n\n}'
    }
  };

  return (
    <div className="companion-mode container mx-auto px-4">
      <div className="companion-layout">
        <div className="flex flex-col bg-[#0A0C1B] rounded-lg p-4 backdrop-blur-sm bg-opacity-80 overflow-hidden">
          <h1 className="text-2xl font-bold text-white mb-4">{mockQuestion.title}</h1>
          <div className="space-y-6">
            <p className="text-gray-300 leading-relaxed">
              {mockQuestion.description}
            </p>

            <div className="space-y-2">
              <h2 className="text-xl font-medium text-white">Example</h2>
              {mockQuestion.examples.map((example, index) => (
                <div key={index} className="bg-[#151933] rounded-md p-4 font-mono text-sm">
                  <div>
                    <span className="text-gray-500">Input: </span>
                    <span className="text-gray-300">{example.input}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Output: </span>
                    <span className="text-gray-300">{example.output}</span>
                  </div>
                </div>
              ))}
            </div>

            <div className="space-y-2">
              <h2 className="text-xl font-medium text-white">Constraints</h2>
              <ul className="space-y-1 text-gray-400 text-sm">
                {mockQuestion.constraints.map((constraint, index) => (
                  <li key={index}>{constraint}</li>
                ))}
              </ul>
            </div>

            <button className="flex items-center space-x-2 text-gray-400 hover:text-white transition-colors text-sm">
              <span>Hide Code</span>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>

        {/* Main Code Editor Panel */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Code Editor */}
          <div className="flex-1 bg-[#1E1E1E] overflow-hidden">
            <div className="h-full overflow-hidden">
              <CodeEditor
                selectedQuestion={mockQuestion}
                onCodeChange={setCurrentCode}
                onLanguageChange={(lang) => {
                  if (lang === 'javascript' || lang === 'python' || lang === 'cpp') {
                    setCurrentLanguage(lang);
                  }
                }}
              />
            </div>
          </div>

          {/* Bottom AI Section with Avatar and Response */}
          <div className="bg-[#0A0C1B] border-t border-gray-800 h-[300px] flex">
            {/* Left side: AI Response Area */}
            <div className="flex-1 p-6 border-r border-gray-800">
              <div className="h-full flex flex-col">
                <div className="flex-1 bg-[#151933] rounded-md p-4 backdrop-blur-sm bg-opacity-80 overflow-y-auto">
                  <AIFeedback feedback={feedback} isThinking={isThinking} />
                </div>
                
                {/* Voice Controls */}
                <div className="flex items-center space-x-4 mt-4">
                  <input
                    type="text"
                    placeholder="Type your message..."
                    className="flex-1 bg-[#151933] text-gray-300 rounded-md px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={userMessage}
                    onChange={(e) => setUserMessage(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                  />
                  {/* VoiceControlButton for speech recognition */}
                  <VoiceControlButton 
                    onTranscriptComplete={handleVoiceTranscriptComplete}
                    onTranscriptChange={handleVoiceTranscript}
                    size="md"
                  />
                  {/* VoiceFeedback for AI responses */}
                  <VoiceFeedback 
                    ref={voiceFeedbackRef}
                    text={feedback.length > 0 ? feedback[feedback.length - 1].message : ''} 
                    autoSpeak={autoSpeak}
                    size="md"
                  />
                  <button 
                    className="p-2.5 rounded-full bg-[#151933] hover:bg-[#1E2340] text-blue-400 hover:text-blue-300 transition-all duration-200 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
                    aria-label="Send message"
                    onClick={() => sendMessage()}
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>

            {/* Right side: AI Avatar */}
            <div className="w-[300px] relative flex items-center justify-center bg-[#151933] bg-opacity-50">
              <div className="w-48 h-48">
                <AIAvatar 
                  selectedQuestion={mockQuestion}
                  currentCode={currentCode}
                  currentLanguage={currentLanguage}
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CompanionMode;
