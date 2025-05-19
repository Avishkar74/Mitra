import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const HomePage = () => {
  const navigate = useNavigate();
  const [selectedLanguage, setSelectedLanguage] = useState<'java' | 'cpp' | 'python'>('java');
  const [pastedQuestion, setPastedQuestion] = useState('');

  const difficultyStats = {
    easy: { solved: 1, total: 5 },
    medium: { solved: 0, total: 5 },
    hard: { solved: 0, total: 5 }
  };

  const totalSolved = Object.values(difficultyStats).reduce((acc, curr) => acc + curr.solved, 0);
  const totalQuestions = Object.values(difficultyStats).reduce((acc, curr) => acc + curr.total, 0);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 py-8 text-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-8">
          {/* Left Panel: User Profile */}
          <div className="md:col-span-3">
            <div className="backdrop-blur-md bg-white/10 rounded-2xl shadow-xl p-6 border border-white/10">
              <div className="flex flex-col items-center space-y-6">
                <div className="w-28 h-28 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center ring-4 ring-purple-500/30 shadow-lg">
                  <span className="text-5xl">👤</span>
                </div>
                <h2 className="text-2xl font-semibold text-white">User Name</h2>
                <button className="w-full py-2.5 px-4 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-lg hover:from-purple-700 hover:to-purple-800 transition-all duration-300 ease-in-out shadow-lg hover:shadow-purple-500/20 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:ring-opacity-50">
                  Edit Profile
                </button>
                
                {/* Language Selection */}
                <div className="w-full space-y-3">
                  <h3 className="text-sm font-medium text-gray-300 uppercase tracking-wider">Language</h3>
                  <div className="flex flex-col gap-2">
                    {['java', 'cpp', 'python'].map((lang) => (
                      <button
                        key={lang}
                        className={`py-2 px-4 rounded-lg text-center font-medium transition-all duration-200 ease-in-out ${
                          selectedLanguage === lang
                            ? 'bg-gradient-to-r from-purple-600 to-purple-700 text-white shadow-lg'
                            : 'bg-white/5 text-gray-300 hover:bg-white/10 backdrop-blur-sm'
                        }`}
                        onClick={() => setSelectedLanguage(lang as typeof selectedLanguage)}
                      >
                        {lang.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Social Links */}
                <div className="w-full space-y-3">
                  <h3 className="text-sm font-medium text-gray-300 uppercase tracking-wider">Links</h3>
                  <div className="flex flex-col gap-2">
                    <button className="w-full py-2.5 px-4 bg-gradient-to-r from-gray-700 to-gray-800 text-white rounded-lg hover:from-gray-800 hover:to-gray-900 transition-all duration-300 ease-in-out shadow-lg hover:shadow-gray-700/20 backdrop-blur-sm">
                      GitHub
                    </button>
                    <button className="w-full py-2.5 px-4 bg-gradient-to-r from-gray-700 to-gray-800 text-white rounded-lg hover:from-gray-800 hover:to-gray-900 transition-all duration-300 ease-in-out shadow-lg hover:shadow-gray-700/20 backdrop-blur-sm">
                      LeetCode
                    </button>
                    <button className="w-full py-2.5 px-4 bg-gradient-to-r from-gray-700 to-gray-800 text-white rounded-lg hover:from-gray-800 hover:to-gray-900 transition-all duration-300 ease-in-out shadow-lg hover:shadow-gray-700/20 backdrop-blur-sm">
                      LinkedIn
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Middle Panel: Progress & Question Input */}
          <div className="md:col-span-6 space-y-8">
            {/* Progress Circle */}
            <div className="backdrop-blur-md bg-white/10 rounded-2xl shadow-xl p-8 border border-white/10">
              <div className="flex flex-col items-center">
                <div className="relative w-48 h-48">
                  <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                    <path
                      d="M18 2.0845
                        a 15.9155 15.9155 0 0 1 0 31.831
                        a 15.9155 15.9155 0 0 1 0 -31.831"
                      fill="none"
                      stroke="rgba(255, 255, 255, 0.1)"
                      strokeWidth="2.5"
                      strokeLinecap="round"
                    />
                    <path
                      d="M18 2.0845
                        a 15.9155 15.9155 0 0 1 0 31.831
                        a 15.9155 15.9155 0 0 1 0 -31.831"
                      fill="none"
                      stroke="url(#progressGradient)"
                      strokeWidth="2.5"
                      strokeDasharray={`${(totalSolved / totalQuestions) * 100}, 100`}
                      strokeLinecap="round"
                      className="drop-shadow-[0_0_8px_rgba(168,85,247,0.4)]"
                    />
                    <defs>
                      <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stopColor="#8B5CF6" />
                        <stop offset="100%" stopColor="#D946EF" />
                      </linearGradient>
                    </defs>
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-5xl font-bold text-white">{totalSolved}</span>
                    <span className="text-lg text-gray-400">/ {totalQuestions}</span>
                  </div>
                </div>
                
                <div className="mt-8 grid grid-cols-3 gap-4 w-full">
                  <div className="text-center p-4 backdrop-blur-sm bg-green-500/10 rounded-xl border border-green-500/20">
                    <div className="text-xs font-semibold text-green-400 uppercase tracking-wider">Easy</div>
                    <div className="text-2xl font-bold text-green-500 mt-1">
                      {difficultyStats.easy.solved}/{difficultyStats.easy.total}
                    </div>
                  </div>
                  <div className="text-center p-4 backdrop-blur-sm bg-orange-500/10 rounded-xl border border-orange-500/20">
                    <div className="text-xs font-semibold text-orange-400 uppercase tracking-wider">Medium</div>
                    <div className="text-2xl font-bold text-orange-500 mt-1">
                      {difficultyStats.medium.solved}/{difficultyStats.medium.total}
                    </div>
                  </div>
                  <div className="text-center p-4 backdrop-blur-sm bg-red-500/10 rounded-xl border border-red-500/20">
                    <div className="text-xs font-semibold text-red-400 uppercase tracking-wider">Hard</div>
                    <div className="text-2xl font-bold text-red-500 mt-1">
                      {difficultyStats.hard.solved}/{difficultyStats.hard.total}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Question Input */}
            <div className="backdrop-blur-md bg-white/10 rounded-2xl shadow-xl p-8 border border-white/10">
              <h3 className="text-2xl font-semibold text-white mb-6">Paste Question</h3>
              <textarea
                value={pastedQuestion}
                onChange={(e) => setPastedQuestion(e.target.value)}
                className="w-full h-48 p-4 bg-gray-900/50 border border-white/10 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200 ease-in-out text-gray-100 placeholder-gray-500 resize-none"
                placeholder="Paste your coding question here..."
              />
              <button
                onClick={() => navigate('/solve')}
                className="mt-6 w-full py-4 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-xl hover:from-purple-700 hover:to-purple-800 transition-all duration-300 ease-in-out shadow-lg hover:shadow-purple-500/20 text-lg font-medium focus:outline-none focus:ring-2 focus:ring-purple-500 focus:ring-opacity-50"
              >
                Start Solving
              </button>
            </div>
          </div>

          {/* Right Panel: AI Avatar & Search */}
          <div className="md:col-span-3 space-y-8">
            <div className="backdrop-blur-md bg-white/10 rounded-2xl shadow-xl p-6 border border-white/10">
              <div className="bg-gradient-to-br from-purple-600/20 to-pink-600/20 rounded-xl p-8 flex flex-col items-center justify-center overflow-hidden relative">
                <div className="absolute inset-0 backdrop-blur-sm"></div>
                <div className="relative">
                  <span className="text-7xl animate-pulse">🤖</span>
                </div>
                <p className="mt-4 text-xl font-medium text-white relative">Your AI Coding Buddy</p>
              </div>
            </div>
            
            <div className="backdrop-blur-md bg-white/10 rounded-2xl shadow-xl p-6 border border-white/10">
              <h3 className="text-xl font-semibold text-white mb-4">Search Past Questions</h3>
              <div className="relative">
                <input
                  type="text"
                  placeholder="Search..."
                  className="w-full p-4 bg-gray-900/50 border border-white/10 rounded-xl pl-12 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200 ease-in-out text-gray-100 placeholder-gray-500"
                />
                <svg className="w-5 h-5 absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
