/**
 * 应用全局逻辑
 */

// 全局 API 函数暴露给 window
window.apiRequest = apiRequest;
window.getProblems = getProblems;
window.getProblemDetail = getProblemDetail;
window.syncProblems = syncProblems;
window.syncProblemsUI = syncProblemsUI;
window.submitCode = submitCode;
window.runCode = runCode;
window.getSubmissions = getSubmissions;
window.getLanguages = getLanguages;
window.getTemplate = getTemplate;
window.showToast = showToast;
window.formatTime = formatTime;
window.getLanguageName = getLanguageName;

// 文档加载完成后的初始化
document.addEventListener('DOMContentLoaded', () => {
    console.log('LeetCode ACM Editor loaded');

    // 检查是否是首页且没有数据，提示用户同步
    if (window.location.pathname === '/') {
        setTimeout(async () => {
            try {
                const response = await getProblems({ per_page: 1 });
                if (response.total === 0) {
                    showToast('数据库为空，请点击"同步题目"按钮获取数据', 'info');
                }
            } catch (error) {
                // 忽略错误
            }
        }, 1000);
    }
});
