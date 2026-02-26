/**
 * 题目列表逻辑
 */

function problemList() {
    return {
        problems: [],
        page: 1,
        total: 0,
        totalPages: 1,
        difficulty: '',
        search: '',
        loading: false,

        async loadProblems(newPage = 1) {
            this.loading = true;
            this.page = newPage;

            try {
                const params = {
                    page: this.page,
                    per_page: 50
                };

                if (this.difficulty) {
                    params.difficulty = this.difficulty;
                }

                if (this.search) {
                    params.search = this.search;
                }

                const response = await getProblems(params);
                this.problems = response.data;
                this.total = response.total;
                this.totalPages = Math.ceil(this.total / 50) || 1;
            } catch (error) {
                console.error('Failed to load problems:', error);
                showToast('加载题目失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        setDifficulty(diff) {
            this.difficulty = diff;
            this.page = 1;
            this.loadProblems();
        },

        goToProblem(problemId) {
            window.location.href = `/problem/${problemId}`;
        },

        getPageNumbers() {
            const pages = [];
            const maxVisible = 5;

            if (this.totalPages <= maxVisible) {
                for (let i = 1; i <= this.totalPages; i++) {
                    pages.push(i);
                }
            } else {
                // 总是显示第一页和最后一页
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
