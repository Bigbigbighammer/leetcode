/**
 * 题目编辑器逻辑
 */

let monacoEditor = null;

function problemEditor(problemId, problemTitle, problemDifficulty) {
    return {
        problemId: problemId,
        problemTitle: problemTitle,
        problemDifficulty: problemDifficulty,
        language: 'python',
        code: '',
        output: {
            success: false,
            content: '',
            error: '',
            runtime: 0
        },
        outputType: 'empty',
        outputTitle: '输出',
        running: false,
        submitting: false,
        submitResult: {
            status: '',
            passed: 0,
            total: 0,
            runtime: 0,
            test_cases: [],
            error_message: ''
        },

        async initEditor() {
            await this.loadProblemDetail();
            await this.loadTemplate();
            this.initMonacoEditor();
            this.loadSavedCode();
        },

        async loadProblemDetail() {
            try {
                const response = await getProblemDetail(this.problemId);
                const problem = response.data;

                const contentDiv = document.getElementById('problem-content');
                contentDiv.innerHTML = `
                    <div class="mb-4">
                        <h3 class="font-bold text-lg mb-2">题目描述</h3>
                        <div class="problem-content text-gray-300">${problem.content || '暂无描述'}</div>
                    </div>
                    ${problem.tags && problem.tags.length > 0 ? `
                    <div class="mb-4">
                        <h3 class="font-bold text-lg mb-2">标签</h3>
                        <div class="flex flex-wrap gap-2">
                            ${problem.tags.map(tag => `
                                <span class="bg-gray-700 px-2 py-1 rounded text-sm">${tag}</span>
                            `).join('')}
                        </div>
                    </div>
                    ` : ''}
                `;
            } catch (error) {
                console.error('Failed to load problem detail:', error);
            }
        },

        async loadTemplate() {
            try {
                const response = await getTemplate(this.language);
                this.code = response.data.code;
            } catch (error) {
                console.error('Failed to load template:', error);
            }
        },

        initMonacoEditor() {
            require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.45.0/min/vs' } });

            require(['vs/editor/editor.main'], () => {
                monacoEditor = monaco.editor.create(document.getElementById('monaco-editor'), {
                    value: this.code,
                    language: this.getMonacoLanguage(),
                    theme: 'vs-dark',
                    fontSize: 14,
                    minimap: { enabled: true },
                    automaticLayout: true,
                    scrollBeyondLastLine: false,
                    padding: { top: 10 },
                    suggest: {
                        showKeywords: true,
                        showSnippets: true,
                    },
                });

                // 监听代码变化
                monacoEditor.onDidChangeModelContent(() => {
                    this.code = monacoEditor.getValue();
                    this.saveCode();
                });
            });
        },

        getMonacoLanguage() {
            const langMap = {
                'python': 'python',
                'python3': 'python',
                'java': 'java',
                'cpp': 'cpp',
                'javascript': 'javascript',
                'go': 'go'
            };
            return langMap[this.language] || 'plaintext';
        },

        async changeLanguage() {
            // 保存当前代码
            this.saveCode();

            // 切换语言
            await this.loadTemplate();

            // 更新编辑器语言
            if (monacoEditor) {
                monaco.editor.setModelLanguage(monacoEditor.getModel(), this.getMonacoLanguage());
                monacoEditor.setValue(this.code);
            }

            this.clearOutput();
        },

        async runCode() {
            this.running = true;
            this.outputType = 'run';
            this.output = {
                success: false,
                content: '',
                error: '',
                runtime: 0
            };
            this.outputTitle = '运行结果';

            try {
                const response = await runCode({
                    language: this.language,
                    code: this.code,
                    input: ''
                });

                this.output.success = response.data.success;
                this.output.content = response.data.output || '';
                this.output.error = response.data.error || '';
                this.output.runtime = response.data.runtime || 0;
            } catch (error) {
                this.output.success = false;
                this.output.error = error.message;
            } finally {
                this.running = false;
                this.scrollOutputIntoView();
            }
        },

        async submitCode() {
            this.submitting = true;
            this.outputType = 'submit';
            this.outputTitle = '提交结果';
            this.submitResult = {
                status: '',
                passed: 0,
                total: 0,
                runtime: 0,
                test_cases: [],
                error_message: ''
            };

            try {
                const response = await submitCode({
                    problem_id: this.problemId,
                    language: this.language,
                    code: this.code
                });

                const data = response.data;
                this.submitResult.status = data.status;
                this.submitResult.passed = data.passed;
                this.submitResult.total = data.total;
                this.submitResult.runtime = data.runtime;
                this.submitResult.test_cases = data.test_cases || [];
                this.submitResult.error_message = data.error_message;

                if (data.status === 'Accepted') {
                    showToast('恭喜！提交通过！', 'success');
                }
            } catch (error) {
                this.submitResult.status = 'Error';
                this.submitResult.error_message = error.message;
                showToast('提交失败: ' + error.message, 'error');
            } finally {
                this.submitting = false;
                this.scrollOutputIntoView();
            }
        },

        scrollOutputIntoView() {
            const panel = document.getElementById('output-panel');
            if (panel) {
                panel.scrollIntoView({ behavior: 'smooth', block: 'end' });
            }
        },

        clearOutput() {
            this.outputType = 'empty';
            this.output = {
                success: false,
                content: '',
                error: '',
                runtime: 0
            };
            this.submitResult = {
                status: '',
                passed: 0,
                total: 0,
                runtime: 0,
                test_cases: [],
                error_message: ''
            };
        },

        saveCode() {
            const key = `code_${this.problemId}_${this.language}`;
            localStorage.setItem(key, this.code);
        },

        loadSavedCode() {
            const key = `code_${this.problemId}_${this.language}`;
            const saved = localStorage.getItem(key);
            if (saved) {
                this.code = saved;
                if (monacoEditor) {
                    monacoEditor.setValue(this.code);
                }
            }
        }
    };
}
