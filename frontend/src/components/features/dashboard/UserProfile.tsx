import React from 'react';

const UserProfile: React.FC = () => {
  return (
    <div className="flex flex-col items-center gap-2 p-2">
      <div className="w-16 h-16 rounded-full bg-gray-300 dark:bg-gray-600 flex items-center justify-center text-2xl font-bold text-gray-700 dark:text-gray-200">
        {/* User photo placeholder */}
        <span>U</span>
      </div>
      <div className="font-semibold text-gray-800 dark:text-gray-100">User Name</div>
      <button className="mt-1 px-3 py-1 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-200 rounded text-sm font-semibold cursor-not-allowed opacity-60">Edit Profile</button>
      <div className="flex flex-col gap-1 mt-4 w-full items-start">
        <a href="#" className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 transition-colors">GitHub</a>
        <a href="#" className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 transition-colors">LeetCode</a>
        <a href="#" className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 transition-colors">LinkedIn</a>
      </div>
    </div>
  );
};

export default UserProfile; 