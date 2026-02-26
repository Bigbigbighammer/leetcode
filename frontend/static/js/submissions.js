/**
 * 提交记录逻辑
 */

function submissionList(problemId, initialPage = 1) {
    return {
        problemId: problemId,
        submissions: [],
        page: initialPage,
        total: 0,
        totalPages: 1,
        loading: false,

        async loadSubmissions(newPage = 1) {
            this.loading = true;
            this.page = newPage;

            try {
                const params = {
                    page: this.page,
                    per_page: 20
                };

                if (this.problemId) {
                    params.problem_id = this.problemId;
                }

                const response = await getSubmissions(params);
                this.submissions = response.data;
                this.total = response.total;
                this.totalPages = Math.ceil(this.total / 20) || 1;
            } catch (error) {
                console.error('Failed to load submissions:', error);
                showToast('加载提交记录失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        formatTime(timestamp) {
            return window.formatTime(timestamp);
        },

        getLanguageName(langKey) {
            return window.getLanguageName(langKey);
        },

        getPageNumbers() {
            const pages = [];
            const maxVisible = 5;

            if (this.totalPages <= maxVisible) {
                for (let i = 1; i <= this.totalPages; i++) {
                    pages.push(i);
                }
            } else {
                pages.push(1);

                let start = Math.max(2, this.page - 1);
                let end = Math.min(this.totalPages - 1, this.page + 1);

                if (start > 2) {
                    pages.push('...');
                }

                for (let i = start; i <= end; i++) {
                    pages.push(i);
                }

                if (end < this.totalPages - 1) {
                    pages.push('...');
                }

                pages.push(this.totalPages);
            }

            return pages;
        }
    };
}
