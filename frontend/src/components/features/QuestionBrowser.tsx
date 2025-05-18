import React, { useState, useEffect } from 'react';
import { CodingQuestion } from '../../types/questions';
import { getQuestionsByDifficulty } from '../../constants/mockData';

interface QuestionBrowserProps {
  onQuestionSelect?: (question: CodingQuestion) => void;
}

/**
 * QuestionBrowser - Component for browsing and selecting questions
 * Allows filtering by difficulty and searching by keywords
 */
const QuestionBrowser: React.FC<QuestionBrowserProps> = ({ onQuestionSelect }) => {
  const [difficulty, setDifficulty] = useState<'all' | 'easy' | 'medium' | 'hard'>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [questions, setQuestions] = useState<CodingQuestion[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedQuestionId, setSelectedQuestionId] = useState<number | null>(null);
  
  // Load questions on component mount or when difficulty changes
  useEffect(() => {
    setLoading(true);
    
    // Simulate API call with delay
    const timer = setTimeout(() => {
      setQuestions(getQuestionsByDifficulty(difficulty));
      setLoading(false);
    }, 500);
    
    return () => clearTimeout(timer);
  }, [difficulty]);
  
  // Filter questions based on search query
  const filteredQuestions = questions.filter(q => 
    q.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    q.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
    q.category.toLowerCase().includes(searchQuery.toLowerCase())
  );
  
  // Handle question selection
  const handleQuestionSelect = (question: CodingQuestion) => {
    setSelectedQuestionId(question.id);
    if (onQuestionSelect) {
      onQuestionSelect(question);
    }
  };
  
  // Count questions by difficulty
  const easyCount = getQuestionsByDifficulty('easy').length;
  const mediumCount = getQuestionsByDifficulty('medium').length;
  const hardCount = getQuestionsByDifficulty('hard').length;
  
  // CSS class mapping for difficulty badges
  const difficultyClasses: Record<string, string> = {
    easy: 'bg-green-100 text-green-800',
    medium: 'bg-yellow-100 text-yellow-800',
    hard: 'bg-red-100 text-red-800'
  };

  return (
    <div className="question-browser p-4 bg-white rounded-lg shadow">
      <h2 className="text-xl font-bold mb-4">Coding Problems</h2>
      
      <div className="search-bar mb-4">
        <input 
          type="text" 
          placeholder="Search questions..." 
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>
      
      <div className="difficulty-filters flex mb-4 gap-2">
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'all' ? 'bg-blue-600 text-white' : 'bg-gray-100'}`}
          onClick={() => setDifficulty('all')}
        >
          All
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'easy' ? 'bg-green-600 text-white' : 'bg-green-100'}`}
          onClick={() => setDifficulty('easy')}
        >
          Easy ({easyCount})
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'medium' ? 'bg-yellow-600 text-white' : 'bg-yellow-100'}`}
          onClick={() => setDifficulty('medium')}
        >
          Medium ({mediumCount})
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'hard' ? 'bg-red-600 text-white' : 'bg-red-100'}`}
          onClick={() => setDifficulty('hard')}
        >
          Hard ({hardCount})
        </button>
      </div>
      
      <div className="question-list flex flex-col gap-2">
        {loading ? (
          <div className="loading-indicator p-4 text-center">
            <p>Loading questions...</p>
          </div>
        ) : filteredQuestions.length > 0 ? (
          filteredQuestions.map(question => (
            <div 
              key={question.id} 
              className={`question-item p-3 border rounded-lg cursor-pointer hover:bg-gray-50 transition-colors ${selectedQuestionId === question.id ? 'border-blue-500 bg-blue-50' : ''}`}
              onClick={() => handleQuestionSelect(question)}
            >
              <div className="flex justify-between items-center">
                <h3 className="font-medium">{question.title}</h3>
                <div className="flex gap-2">
                  <span className={`difficulty-badge px-2 py-1 text-xs rounded-full ${difficultyClasses[question.difficulty]}`}>
                    {question.difficulty}
                  </span>
                  <span className="category-badge px-2 py-1 text-xs rounded-full bg-gray-100 text-gray-800">
                    {question.category}
                  </span>
                </div>
              </div>
              {selectedQuestionId === question.id && (
                <p className="text-sm text-gray-600 mt-2 line-clamp-2">{question.description.substring(0, 100)}...</p>
              )}
            </div>
          ))
        ) : (
          <div className="no-results p-4 text-center bg-gray-50 rounded-lg">
            <p>No matching questions found.</p>
            <button className="text-blue-600 mt-2" onClick={() => { setSearchQuery(''); setDifficulty('all'); }}>
              Reset filters
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default QuestionBrowser;
