/**
 * 小红书风格图文生成器 - JavaScript交互脚本
 * 实现API密钥验证、文件上传、表单提交等功能
 */

// 全局变量
let isApiKeyValid = false;
let isGenerating = false;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * 初始化应用
 */
function initializeApp() {
    setupFileUpload();
    setupFormValidation();
    setupNotificationSystem();
    
    // 添加一些可爱的交互效果
    addInteractiveEffects();
}

/**
 * 切换API密钥显示/隐藏
 */
function toggleApiKeyVisibility() {
    const input = document.getElementById('api_key');
    const button = document.querySelector('.toggle-visibility i');
    
    if (input.type === 'password') {
        input.type = 'text';
        button.className = 'fas fa-eye-slash';
    } else {
        input.type = 'password';
        button.className = 'fas fa-eye';
    }
}

/**
 * 验证API密钥
 */
async function validateApiKey() {
    const apiKeyInput = document.getElementById('api_key');
    const apiKey = apiKeyInput.value.trim();
    const validateBtn = document.querySelector('.validate-key');
    const statusDiv = document.getElementById('apiKeyStatus');
    
    if (!apiKey) {
        showNotification('请输入API密钥', 'warning');
        return;
    }
    
    // 显示加载状态
    validateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 验证中...';
    validateBtn.disabled = true;
    
    try {
        const response = await fetch('/validate_key', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ api_key: apiKey })
        });
        
        const data = await response.json();
        
        if (data.success) {
            isApiKeyValid = true;
            statusDiv.className = 'api-key-status success';
            statusDiv.innerHTML = `
                <i class="fas fa-check-circle"></i>
                ${data.message}
            `;
            showNotification('API密钥验证成功！', 'success');
            
            // 添加成功动画效果
            apiKeyInput.style.borderColor = '#28a745';
            setTimeout(() => {
                apiKeyInput.style.borderColor = '#667eea';
            }, 2000);
        } else {
            isApiKeyValid = false;
            statusDiv.className = 'api-key-status error';
            statusDiv.innerHTML = `
                <i class="fas fa-exclamation-circle"></i>
                ${data.message}
            `;
            showNotification(data.message, 'error');
        }
    } catch (error) {
        isApiKeyValid = false;
        statusDiv.className = 'api-key-status error';
        statusDiv.innerHTML = `
            <i class="fas fa-exclamation-circle"></i>
            网络错误，请稍后重试
        `;
        showNotification('网络错误，请稍后重试', 'error');
    } finally {
        // 恢复按钮状态
        validateBtn.innerHTML = '<i class="fas fa-check"></i> 验证';
        validateBtn.disabled = false;
    }
}

/**
 * 设置文件上传功能
 */
function setupFileUpload() {
    const uploadArea = document.querySelector('.file-upload-area');
    const fileInput = document.getElementById('banner_image');
    
    // 拖拽上传
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#667eea';
        uploadArea.style.background = 'rgba(102, 126, 234, 0.1)';
    });
    
    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#e1e5e9';
        uploadArea.style.background = '#fafbfc';
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#e1e5e9';
        uploadArea.style.background = '#fafbfc';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect(fileInput);
        }
    });
}

/**
 * 处理文件选择
 */
function handleFileSelect(input) {
    const file = input.files[0];
    const previewDiv = document.getElementById('filePreview');
    
    if (!file) {
        previewDiv.innerHTML = '';
        return;
    }
    
    // 验证文件类型
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
        showNotification('不支持的文件格式，请上传图片文件', 'error');
        input.value = '';
        return;
    }
    
    // 验证文件大小 (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showNotification('文件过大，请选择小于16MB的图片', 'error');
        input.value = '';
        return;
    }
    
    // 显示预览
    const reader = new FileReader();
    reader.onload = function(e) {
        previewDiv.innerHTML = `
            <img src="${e.target.result}" alt="预览图片" style="max-width: 200px; max-height: 150px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
            <div class="file-info">
                <i class="fas fa-file-image"></i>
                ${file.name} (${formatFileSize(file.size)})
            </div>
        `;
        
        // 添加上传成功动画
        previewDiv.style.animation = 'fadeIn 0.5s ease';
    };
    reader.readAsDataURL(file);
}

/**
 * 格式化文件大小
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * 设置表单验证
 */
function setupFormValidation() {
    const form = document.getElementById('generateForm');
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        if (isGenerating) {
            return;
        }
        
        // 验证表单
        if (!validateForm()) {
            return;
        }
        
        await submitForm();
    });
}

/**
 * 验证表单
 */
function validateForm() {
    const mainTitle = document.getElementById('main_title').value.trim();
    const bodyText = document.getElementById('body_text').value.trim();
    const apiKey = document.getElementById('api_key').value.trim();
    
    if (!apiKey) {
        showNotification('请输入API密钥', 'warning');
        document.getElementById('api_key').focus();
        return false;
    }
    
    if (!isApiKeyValid) {
        showNotification('请先验证API密钥', 'warning');
        return false;
    }
    
    if (!mainTitle) {
        showNotification('请输入主标题', 'warning');
        document.getElementById('main_title').focus();
        return false;
    }
    
    if (mainTitle.length > 50) {
        showNotification('主标题不能超过50个字符', 'warning');
        document.getElementById('main_title').focus();
        return false;
    }
    
    if (!bodyText) {
        showNotification('请输入正文内容', 'warning');
        document.getElementById('body_text').focus();
        return false;
    }
    
    return true;
}

/**
 * 提交表单
 */
async function submitForm() {
    const form = document.getElementById('generateForm');
    const generateBtn = document.getElementById('generateBtn');
    const formData = new FormData(form);
    
    // 设置加载状态
    isGenerating = true;
    generateBtn.classList.add('loading');
    generateBtn.disabled = true;
    
    try {
        showNotification('正在生成图片，请稍等...', 'info');
        
        const response = await fetch('/generate', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('图片生成成功！', 'success');
            displayResult(data);
        } else {
            showNotification(data.message || '生成失败，请稍后重试', 'error');
        }
    } catch (error) {
        console.error('生成过程出错:', error);
        showNotification('网络错误，请稍后重试', 'error');
    } finally {
        // 恢复按钮状态
        isGenerating = false;
        generateBtn.classList.remove('loading');
        generateBtn.disabled = false;
    }
}

/**
 * 显示生成结果
 */
function displayResult(data) {
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    if (data.images && data.images.length > 0) {
        let resultHTML = '';
        
        data.images.forEach((image, index) => {
            resultHTML += `
                <div class="result-item">
                    <img src="${image.url}" alt="${data.title} - 第${index + 1}页" />
                    <div class="result-item-info">
                        <div class="result-item-title">${data.title} - 第${index + 1}页</div>
                        <div class="result-item-actions">
                            <button class="download-btn" onclick="downloadImage('${image.url}', '${image.filename}')">
                                <i class="fas fa-download"></i> 下载
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
        
        resultContent.innerHTML = resultHTML;
    } else {
        resultContent.innerHTML = `
            <div style="text-align: center; padding: 40px; color: #666;">
                <i class="fas fa-check-circle" style="font-size: 48px; color: #28a745; margin-bottom: 15px;"></i>
                <h3>生成完成</h3>
                <p>图片正在处理中，请稍后查看输出目录</p>
            </div>
        `;
    }
    
    resultSection.style.display = 'block';
    
    // 滚动到结果区域
    resultSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * 下载图片
 */
function downloadImage(url, filename) {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('图片下载已开始', 'success');
}

/**
 * 填充灵感模板
 */
function fillInspirationTemplate(title, content) {
    const mainTitleInput = document.getElementById('main_title');
    const bodyTextInput = document.getElementById('body_text');
    
    // 填充标题和内容
    mainTitleInput.value = title;
    bodyTextInput.value = content;
    
    // 添加填充动画效果
    mainTitleInput.style.background = 'rgba(102, 126, 234, 0.1)';
    bodyTextInput.style.background = 'rgba(102, 126, 234, 0.1)';
    
    setTimeout(() => {
        mainTitleInput.style.background = 'white';
        bodyTextInput.style.background = 'white';
    }, 1000);
    
    // 滚动到表单区域
    document.getElementById('main_title').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
    
    showNotification(`已填充"${title}"模板内容！`, 'success');
}

/**
 * 开始新的生成任务
 */
function startNewGeneration() {
    const resultSection = document.getElementById('resultSection');
    const form = document.getElementById('generateForm');
    
    // 隐藏结果区域
    resultSection.style.display = 'none';
    
    // 清空表单（保留API密钥）
    document.getElementById('main_title').value = '';
    document.getElementById('subtitle').value = '';
    document.getElementById('body_text').value = '';
    document.getElementById('banner_image').value = '';
    document.getElementById('filePreview').innerHTML = '';
    
    // 滚动到表单顶部
    form.scrollIntoView({ behavior: 'smooth' });
    
    showNotification('已清空表单，可以开始新的创作', 'info');
}

/**
 * 通知系统
 */
function setupNotificationSystem() {
    // 创建通知容器（如果不存在）
    if (!document.getElementById('notificationContainer')) {
        const container = document.createElement('div');
        container.id = 'notificationContainer';
        container.className = 'notification-container';
        document.body.appendChild(container);
    }
}

/**
 * 显示通知
 */
function showNotification(message, type = 'info') {
    const container = document.getElementById('notificationContainer');
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    const iconMap = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        warning: 'fas fa-exclamation-triangle',
        info: 'fas fa-info-circle'
    };
    
    notification.innerHTML = `
        <div class="notification-icon">
            <i class="${iconMap[type] || iconMap.info}"></i>
        </div>
        <div class="notification-message">${message}</div>
    `;
    
    container.appendChild(notification);
    
    // 自动移除通知
    setTimeout(() => {
        if (notification.parentNode) {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                notification.remove();
            }, 300);
        }
    }, 5000);
}

/**
 * 添加交互效果
 */
function addInteractiveEffects() {
    // 为输入框添加焦点动画
    const inputs = document.querySelectorAll('input, textarea');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentNode.style.transform = 'translateY(-2px)';
        });
        
        input.addEventListener('blur', function() {
            this.parentNode.style.transform = 'translateY(0)';
        });
    });
    
    // 为按钮添加点击波纹效果
    const buttons = document.querySelectorAll('button');
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.cssText = `
                position: absolute;
                width: ${size}px;
                height: ${size}px;
                left: ${x}px;
                top: ${y}px;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 50%;
                transform: scale(0);
                animation: ripple 0.6s linear;
                pointer-events: none;
            `;
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
}

// 添加波纹动画CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);
