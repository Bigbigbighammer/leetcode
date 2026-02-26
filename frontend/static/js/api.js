/**
 * API 调用封装
 */

const API_BASE = '/api';

/**
 * API 请求基础函数
 */
async function apiRequest(endpoint, options = {}) {
    const url = API_BASE + endpoint;

    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        }
    };

    const config = { ...defaultOptions, ...options };

    try {
        const response = await fetch(url, config);
        const contentType = response.headers.get('content-type') || '';
        let data = null;

        if (contentType.includes('application/json')) {
            data = await response.json();
        } else {
            const text = await response.text();
            throw new Error(text || `HTTP ${response.status}`);
        }

        if (!response.ok || !data.success) {
            const message = data.error || `HTTP ${response.status}`;
            throw new Error(message);
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * 获取题目列表
 */
async function getProblems(params = {}) {
    const queryParams = new URLSearchParams(params).toString();
    return apiRequest(`/problems${queryParams ? '?' + queryParams : ''}`);
}

/**
 * 获取题目详情
 */
async function getProblemDetail(problemId) {
    return apiRequest(`/problems/${problemId}`);
}

/**
 * 同步题目
 */
async function syncProblems() {
    return apiRequest('/problems/sync', {
        method: 'POST'
    });
}

/**
 * 提交代码
 */
async function submitCode(data) {
    return apiRequest('/submit', {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 运行代码
 */
async function runCode(data) {
    return apiRequest('/run', {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 获取提交记录
 */
async function getSubmissions(params = {}) {
    const queryParams = new URLSearchParams(params).toString();
    return apiRequest(`/submissions${queryParams ? '?' + queryParams : ''}`);
}

/**
 * 获取支持的语言列表
 */
async function getLanguages() {
    return apiRequest('/languages');
}

/**
 * 获取语言模板
 */
async function getTemplate(language) {
    return apiRequest(`/template/${language}`);
}

/**
 * 显示 Toast 通知
 */
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    const toastContent = document.getElementById('toast-content');

    const bgColor = type === 'success' ? 'bg-green-600' :
                    type === 'error' ? 'bg-red-600' : 'bg-blue-600';

    toastContent.innerHTML = `
        <div class="${bgColor} rounded-lg p-3">
            ${message}
        </div>
    `;

    toast.classList.remove('hidden');

    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

/**
 * 格式化时间
 */
function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    const minute = 60 * 1000;
    const hour = 60 * minute;
    const day = 24 * hour;

    if (diff < minute) {
        return '刚刚';
    } else if (diff < hour) {
        return Math.floor(diff / minute) + '分钟前';
    } else if (diff < day) {
        return Math.floor(diff / hour) + '小时前';
    } else if (diff < 7 * day) {
        return Math.floor(diff / day) + '天前';
    } else {
        return date.toLocaleDateString('zh-CN', {
            month: '2-digit',
            day: '2-digit'
        });
    }
}

/**
 * 语言名称映射
 */
const LANGUAGE_NAMES = {
    'python': 'Python 3',
    'python3': 'Python 3',
    'java': 'Java',
    'cpp': 'C++',
    'javascript': 'JavaScript',
    'go': 'Go'
};

function getLanguageName(langKey) {
    return LANGUAGE_NAMES[langKey] || langKey;
}

/**
 * 全局同步题目函数
 */
function syncProblemsUI() {
    showToast('开始同步题目...', 'info');

    syncProblems()
        .then(result => {
            showToast(
                `同步完成！新增 ${result.data.added} 题，更新 ${result.data.updated || 0} 题`,
                'success'
            );
            // 刷新页面
            setTimeout(() => location.reload(), 1000);
        })
        .catch(error => {
            showToast('同步失败: ' + error.message, 'error');
        });
}
