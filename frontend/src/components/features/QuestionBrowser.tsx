import React, { useState, useEffect, useCallback, useMemo } from 'react';
import type { CodingQuestion } from '../../types/questions';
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
  const [error, setError] = useState<string | null>(null);
  const [selectedQuestionId, setSelectedQuestionId] = useState<number | null>(null);
  
  // Load questions on component mount or when difficulty changes
  useEffect(() => {
    setLoading(true);
    setError(null);
    
    // Simulate API call with delay
    const timer = setTimeout(() => {
      try {
        const questionsData = getQuestionsByDifficulty(difficulty);
        setQuestions(questionsData);
      } catch (err) {
        console.error('Error loading questions:', err);
        setError('Failed to load questions. Please try again.');
        // Provide fallback empty array if data loading fails
        setQuestions([]);
      } finally {
        setLoading(false);
      }
    }, 500);
    
    return () => clearTimeout(timer);
  }, [difficulty]);
  
  // Filter questions based on search query using memoization
  const filteredQuestions = useMemo(() => {
    if (!searchQuery.trim()) return questions;
    
    const lowerCaseQuery = searchQuery.toLowerCase();
    return questions.filter(q => 
      q.title.toLowerCase().includes(lowerCaseQuery) ||
      q.description.toLowerCase().includes(lowerCaseQuery) ||
      q.category.toLowerCase().includes(lowerCaseQuery)
    );
  }, [questions, searchQuery]);
  
  // Handle question selection
  const handleQuestionSelect = useCallback((question: CodingQuestion) => {
    setSelectedQuestionId(question.id);
    if (onQuestionSelect) {
      onQuestionSelect(question);
    }
  }, [onQuestionSelect]);
  
  // Handle reset filters
  const resetFilters = useCallback(() => {
    setSearchQuery(''); 
    setDifficulty('all');
    setError(null);
  }, []);
  
  // Count questions by difficulty (memoized)
  const questionCounts = useMemo(() => {
    return {
      easy: getQuestionsByDifficulty('easy').length,
      medium: getQuestionsByDifficulty('medium').length,
      hard: getQuestionsByDifficulty('hard').length,
      total: getQuestionsByDifficulty('all').length
    };
  }, []);
  
  // CSS class mapping for difficulty badges
  const difficultyClasses: Record<string, string> = {
    easy: 'bg-green-100 text-green-800',
    medium: 'bg-yellow-100 text-yellow-800',
    hard: 'bg-red-100 text-red-800'
  };

  // Retry loading questions
  const handleRetry = () => {
    setLoading(true);
    setError(null);
    
    setTimeout(() => {
      try {
        const questionsData = getQuestionsByDifficulty(difficulty);
        setQuestions(questionsData);
        setLoading(false);
      } catch (err) {
        console.error('Error retrying load questions:', err);
        setError('Failed to load questions. Please try again.');
        setQuestions([]);
        setLoading(false);
      }
    }, 500);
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
          All ({questionCounts.total})
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'easy' ? 'bg-green-600 text-white' : 'bg-green-100'}`}
          onClick={() => setDifficulty('easy')}
        >
          Easy ({questionCounts.easy})
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'medium' ? 'bg-yellow-600 text-white' : 'bg-yellow-100'}`}
          onClick={() => setDifficulty('medium')}
        >
          Medium ({questionCounts.medium})
        </button>
        <button 
          className={`px-3 py-1 rounded-md ${difficulty === 'hard' ? 'bg-red-600 text-white' : 'bg-red-100'}`}
          onClick={() => setDifficulty('hard')}
        >
          Hard ({questionCounts.hard})
        </button>
      </div>
      
      <div className="question-list flex flex-col gap-2">
        {loading ? (
          <div className="loading-indicator p-6 text-center">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500 mb-2"></div>
            <p>Loading questions...</p>
          </div>
        ) : error ? (          <div data-testid="error-container" className="error-container p-4 bg-red-50 border border-red-200 rounded-lg text-center">
            <p className="text-red-600 mb-3">{error}</p>
            <button 
              className="px-3 py-1 bg-red-600 text-white rounded-md hover:bg-red-700 mr-2"
              onClick={handleRetry}
            >
              Retry
            </button>
            <button 
              className="px-3 py-1 bg-gray-400 text-white rounded-md hover:bg-gray-500"
              onClick={resetFilters}
            >
              Reset Filters
            </button>
          </div>
        ) : filteredQuestions.length > 0 ? (
          filteredQuestions.map(question => (          <div 
              key={question.id} 
              data-testid="question-item"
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
            <button className="text-blue-600 mt-2" onClick={resetFilters}>
              Reset filters
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default QuestionBrowser;
