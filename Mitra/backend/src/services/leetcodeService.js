const { LeetCode } = require('leetcode-query');

class LeetCodeService {
  constructor() {
    this.leetcode = new LeetCode();
  }

  /**
   * Get problems with filters
   * @param {Object} options
   * @param {number} options.limit
   * @param {number} options.skip
   * @param {string} options.difficulty
   * @param {string[]} options.tags
   */
  async getProblems(options) {
    return this.leetcode.problems(options);
  }

  /**
   * Get problem by titleSlug
   * @param {string} titleSlug
   */
  async getProblem(titleSlug) {
    return this.leetcode.problem(titleSlug);
  }

  /**
   * Search problems
   * @param {Object} options
   * @param {string} options.query
   * @param {number} options.limit
   * @param {number} options.skip
   */
  async searchProblems(options) {
    return this.leetcode.searchProblems(options);
  }

  /**
   * Get user profile
   * @param {string} username
   */
  async getUserProfile(username) {
    return this.leetcode.user(username);
  }
}

module.exports = new LeetCodeService(); 