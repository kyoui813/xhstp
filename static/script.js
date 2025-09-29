/**
 * 小红书风格图文生成器 - JavaScript交互脚本
 * 实现API密钥验证、文件上传、表单提交等功能
 */

// 全局变量
let isApiKeyValid = false;
let isGenerating = false;
let currentFetchController = null; // 用于取消网络请求
let lastDownloadedImages = []; // 缓存上次生成的图片列表

// 头像裁剪相关变量
let cropData = {
    image: null,
    scale: 1,
    x: 0,
    y: 0,
    originalWidth: 0,
    originalHeight: 0
};

// 创作灵感生成相关变量
let currentInspirationType = null;
let modalApiKeyValid = false;
let modalMode = 'inspiration'; // 'inspiration' 或 'generate'
let currentInspirationController = null; // 用于取消灵感生成请求

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('页面DOM加载完成，开始初始化');
    initializeApp();
    console.log('initializeApp完成，开始loadStoredData');
    loadStoredData(); // 加载存储的数据
    console.log('loadStoredData调用完成');
});

/**
 * 初始化应用
 */
function initializeApp() {
    setupFileUpload();
    setupFormValidation();
    setupNotificationSystem();
    setupAvatarUpload();
    setupDownloadAllButton();
    
    // 添加一些可爱的交互效果
    addInteractiveEffects();
}

/**
 * 设置全部下载按钮
 */
function setupDownloadAllButton() {
    const downloadAllBtn = document.getElementById('downloadAllBtn');
    if (downloadAllBtn) {
        downloadAllBtn.addEventListener('click', downloadAllImages);
    }
}

/**
 * 加载存储的数据
 */
function loadStoredData() {
    console.log('loadStoredData函数开始执行');
    
    // 加载API密钥
    const storedApiKey = localStorage.getItem('deepseek_api_key');
    console.log('从localStorage获取API密钥:', storedApiKey ? '有数据' : '无数据');
    
    if (storedApiKey) {
        document.getElementById('api_key').value = storedApiKey;
        console.log('已加载存储的API密钥到输入框');
        // 自动验证存储的API密钥
        setTimeout(() => {
            console.log('开始自动验证API密钥');
            validateApiKey().then(() => {
                console.log('自动验证完成，当前isApiKeyValid状态:', isApiKeyValid);
            });
        }, 500);
    } else {
        console.log('没有找到存储的API密钥');
    }
    
    // 加载头像
    const storedAvatar = localStorage.getItem('user_avatar');
    console.log('从localStorage获取头像:', storedAvatar ? '有数据' : '无数据');
    
    if (storedAvatar) {
        displayAvatar(storedAvatar);
        console.log('已加载存储的头像');
    } else {
        console.log('没有找到存储的头像');
    }
    
    console.log('loadStoredData函数执行完成');
}

/**
 * 保存API密钥到localStorage
 */
function saveApiKey(apiKey) {
    localStorage.setItem('deepseek_api_key', apiKey);
}

/**
 * 保存头像到localStorage
 */
function saveAvatar(avatarData) {
    localStorage.setItem('user_avatar', avatarData);
}

/**
 * 设置头像上传功能
 */
function setupAvatarUpload() {
    const avatarContainer = document.getElementById('avatar-container');
    const avatarUpload = document.getElementById('avatar_upload');
    
    // 点击头像区域也可以上传
    avatarContainer.addEventListener('click', function() {
        avatarUpload.click();
    });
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
    console.log('validateApiKey函数开始执行');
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
            console.log('API密钥验证成功，设置isApiKeyValid为true');
            statusDiv.className = 'api-key-status success';
            statusDiv.innerHTML = `
                <i class="fas fa-check-circle"></i>
                ${data.message}
            `;
            showNotification('API密钥验证成功！', 'success');
            
            // 保存API密钥到localStorage
            saveApiKey(apiKey);
            console.log('API密钥已保存到localStorage');
            
            // 添加成功动画效果
            apiKeyInput.style.borderColor = '#28a745';
            setTimeout(() => {
                apiKeyInput.style.borderColor = '#667eea';
            }, 2000);
        } else {
            isApiKeyValid = false;
            console.log('API密钥验证失败，设置isApiKeyValid为false:', data.message);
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
    
    // 检查元素是否存在（因为我们已经移除了Banner上传功能）
    if (!uploadArea || !fileInput) {
        console.log('文件上传区域不存在，跳过设置（这是正常的，因为已移除Banner上传功能）');
        return;
    }
    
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
 * 处理头像上传
 */
function handleAvatarUpload(input) {
    const file = input.files[0];
    
    if (!file) {
        return;
    }
    
    // 验证文件类型
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
        showNotification('不支持的文件格式，请上传图片文件', 'error');
        input.value = '';
        return;
    }
    
    // 验证文件大小 (5MB限制，因为要存储到localStorage)
    if (file.size > 5 * 1024 * 1024) {
        showNotification('文件过大，请选择小于5MB的图片', 'error');
        input.value = '';
        return;
    }
    
    // 显示裁剪弹窗
    showCropModal(file);
}

/**
 * 压缩并保存头像
 */
function compressAndSaveAvatar(file) {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    const img = new Image();
    
    img.onload = function() {
        // 设置压缩后的尺寸（固定为200x200）
        const targetSize = 200;
        canvas.width = targetSize;
        canvas.height = targetSize;
        
        // 绘制压缩后的图片
        ctx.drawImage(img, 0, 0, targetSize, targetSize);
        
        // 转换为base64并压缩质量
        const compressedDataUrl = canvas.toDataURL('image/jpeg', 0.8);
        
        // 检查压缩后的大小
        const compressedSize = (compressedDataUrl.length * 3) / 4; // 估算字节数
        
        if (compressedSize > 500 * 1024) { // 如果还是超过500KB，进一步压缩
            const furtherCompressedDataUrl = canvas.toDataURL('image/jpeg', 0.6);
            saveAvatar(furtherCompressedDataUrl);
            displayAvatar(furtherCompressedDataUrl);
        } else {
            saveAvatar(compressedDataUrl);
            displayAvatar(compressedDataUrl);
        }
        
        showNotification('头像上传成功！', 'success');
    };
    
    img.src = URL.createObjectURL(file);
}

/**
 * 显示头像
 */
function displayAvatar(avatarData) {
    const avatarImage = document.getElementById('avatar-image');
    const defaultIcon = document.getElementById('default-icon');
    const avatarInfo = document.getElementById('avatarInfo');
    
    avatarImage.src = avatarData;
    avatarImage.style.display = 'block';
    defaultIcon.style.display = 'none';
    
    // 显示头像信息
    avatarInfo.innerHTML = `
        <i class="fas fa-check-circle" style="color: #28a745;"></i>
        头像已设置
    `;
    avatarInfo.classList.add('show');
}

/**
 * 处理文件选择（保留原有功能，用于其他文件上传）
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
    
    // 为副标题输入框添加实时长度验证
    const subtitleInput = document.getElementById('subtitle');
    if (subtitleInput) {
        subtitleInput.addEventListener('input', function(e) {
            const value = e.target.value;
            if (value.length > 10) {
                e.target.value = value.substring(0, 10);
                showNotification('副标题不能超过10个字', 'warning');
            }
        });
    }
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        console.log('表单提交事件触发');
        
        if (isGenerating) {
            console.log('正在生成中，忽略重复提交');
            return;
        }
        
        console.log('开始表单验证');
        // 验证表单
        if (!validateForm()) {
            console.log('表单验证失败');
            return;
        }
        
        console.log('表单验证通过，开始提交');
        await submitForm();
    });
}

/**
 * 验证表单
 */
function validateForm() {
    const mainTitle = document.getElementById('main_title').value.trim();
    const subtitle = document.getElementById('subtitle').value.trim();
    const bodyText = document.getElementById('body_text').value.trim();
    const apiKey = document.getElementById('api_key').value.trim();
    
    console.log('表单验证开始:', {
        mainTitle: mainTitle,
        subtitle: subtitle,
        bodyText: bodyText ? `${bodyText.substring(0, 50)}...` : '空',
        apiKey: apiKey ? '已输入' : '未输入',
        isApiKeyValid: isApiKeyValid
    });
    
    // 验证副标题长度
    if (subtitle && subtitle.length > 10) {
        showNotification('副标题不能超过10个字', 'warning');
        document.getElementById('subtitle').focus();
        return false;
    }
    
    if (!apiKey) {
        showNotification('请输入API密钥', 'warning');
        document.getElementById('api_key').focus();
        return false;
    }
    
    if (!isApiKeyValid) {
        showNotification('请先验证API密钥', 'warning');
        // 临时跳过验证进行测试
        console.log('警告：跳过API密钥验证进行测试');
        // return false;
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
    
    console.log('表单验证通过');
    return true;
}

/**
 * 提交表单
 */
async function submitForm() {
    // 检查API密钥是否为空
    const apiKeyInput = document.getElementById('api_key');
    const apiKey = apiKeyInput ? apiKeyInput.value.trim() : '';
    
    // 如果API密钥为空，显示弹窗
    if (!apiKey) {
        showApiKeyModal('generate');
        return;
    }
    
    // 调用实际提交函数
    await performFormSubmission();
}

/**
 * 执行实际的表单提交
 */
async function performFormSubmission() {
    const form = document.getElementById('generateForm');
    const generateBtn = document.getElementById('generateBtn');
    const formData = new FormData(form);
    
    // 先清空之前的生成结果
    clearPreviousResults();
    
    // 创建AbortController用于取消请求
    currentFetchController = new AbortController();
    
    // 添加头像数据到表单
    const storedAvatar = localStorage.getItem('user_avatar');
    if (storedAvatar) {
        formData.append('avatar_data', storedAvatar);
        console.log('头像数据已添加到表单，数据长度:', storedAvatar.length);
    } else {
        console.log('没有找到存储的头像数据');
    }
    
    // 设置加载状态
    isGenerating = true;
    generateBtn.classList.add('loading');
    generateBtn.disabled = true;
    
    // 显示进度条弹窗
    showProgressModal();
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            body: formData,
            signal: currentFetchController.signal
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log('生成成功，收到的数据:', data);
            
            // 模拟图片生成进度
            const totalPages = data.total_pages + 1; // +1 for cover page
            simulateImageGeneration(totalPages, () => {
                showNotification('图片生成成功！', 'success');
                hideProgressModal();
                displayResult(data);
            });
        } else {
            console.log('生成失败，收到的数据:', data);
            showNotification(data.message || '生成失败，请稍后重试', 'error');
            hideProgressModal();
        }
    } catch (error) {
        console.error('生成过程出错:', error);
        
        // 检查是否是用户取消的请求
        if (error.name === 'AbortError') {
            console.log('用户取消了生成请求');
            showNotification('已取消图片生成', 'info');
        } else {
            showNotification('网络错误，请稍后重试', 'error');
        }
        hideProgressModal();
    } finally {
        // 恢复按钮状态
        isGenerating = false;
        generateBtn.classList.remove('loading');
        generateBtn.disabled = false;
        currentFetchController = null;
    }
}

/**
 * 显示生成结果
 */
function displayResult(data) {
    console.log('displayResult 被调用，数据:', data);
    
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    console.log('resultSection:', resultSection);
    console.log('resultContent:', resultContent);
    
    if (data.images && data.images.length > 0) {
        console.log('找到图片数据，数量:', data.images.length);
        let resultHTML = '';
        
        data.images.forEach((image, index) => {
            resultHTML += `
                <div class="result-item">
                    <img src="${image.url}" alt="${data.title} - 第${index + 1}页" />
                    <div class="result-item-info">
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
        document.getElementById('downloadAllBtn').style.display = 'inline-flex'; // 显示全部下载按钮
        lastDownloadedImages = data.images; // 缓存图片列表用于全部下载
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
    console.log('结果区域已显示，display:', resultSection.style.display);
    
    // 滚动到结果区域
    resultSection.scrollIntoView({ behavior: 'smooth' });
    console.log('已滚动到结果区域');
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
 * 全部下载图片
 */
function downloadAllImages() {
    if (lastDownloadedImages.length === 0) {
        showNotification('没有可下载的图片', 'warning');
        return;
    }

    showNotification(`开始下载全部 ${lastDownloadedImages.length} 张图片...`, 'info');

    let delay = 0;
    lastDownloadedImages.forEach((image, index) => {
        setTimeout(() => {
            downloadImage(image.url, image.filename);
            if (index === lastDownloadedImages.length - 1) {
                showNotification('全部图片下载完成！', 'success');
            }
        }, delay);
        delay += 500; // 每隔0.5秒触发一次下载，避免浏览器拦截
    });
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
 * 清空之前的生成结果
 */
function clearPreviousResults() {
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    // 隐藏结果区域
    resultSection.style.display = 'none';
    resultContent.innerHTML = ''; // 清空结果内容
    document.getElementById('downloadAllBtn').style.display = 'none'; // 隐藏全部下载按钮
    lastDownloadedImages = []; // 清空上次下载缓存
}

/**
 * 开始新的生成任务
 */
function startNewGeneration() {
    clearPreviousResults();

    // 滚动到表单顶部
    document.getElementById('generateForm').scrollIntoView({ behavior: 'smooth' });
    
    showNotification('已清空结果区，可以开始新的创作', 'info');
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

/**
 * 进度条弹窗控制函数
 */

// 显示进度条弹窗
function showProgressModal() {
    const modal = document.getElementById('progressModal');
    modal.style.display = 'flex';
    
    // 重置所有步骤状态
    resetProgressSteps();
    
    // 开始进度模拟
    simulateProgress();
}

// 隐藏进度条弹窗
function hideProgressModal() {
    const modal = document.getElementById('progressModal');
    console.log('隐藏进度条弹窗，modal:', modal);
    if (modal) {
        modal.style.display = 'none';
        console.log('进度条弹窗已隐藏');
    } else {
        console.log('未找到进度条弹窗元素');
    }
}

// 重置进度步骤
function resetProgressSteps() {
    const steps = document.querySelectorAll('.progress-steps-vertical .step');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    
    steps.forEach(step => {
        step.classList.remove('active', 'completed');
    });
    
    progressFill.style.width = '0%';
    progressText.textContent = '准备开始...';
}

// 全局进度追踪变量
let progressTracker = {
    isGenerating: false,
    currentStep: 0,
    totalPages: 0,
    generatedPages: 0
};

// 模拟进度更新
function simulateProgress() {
    const steps = [
        { id: 'step1', text: 'AI正在分析内容...', duration: 3000 },
        { id: 'step2', text: '智能分页处理中...', duration: 2000 },
        { id: 'step3', text: '样式优化处理中...', duration: 1200 },
        { id: 'step_backend', text: '后端处理中，请耐心等待...', duration: 1500 }
    ];
    
    let currentStep = 0;
    let totalDuration = steps.reduce((sum, step) => sum + step.duration, 0);
    let elapsedTime = 0;
    
    function updateStep() {
        if (currentStep >= steps.length) {
            // 后端处理阶段作为等待生成的统一文案
            updateProgressText('后端处理中，请耐心等待...');
            // 在等待后端响应时，让进度条缓慢前进到60%
            simulateWaitingProgress();
            return;
        }
        
        const step = steps[currentStep];
        const stepElement = document.getElementById(step.id);
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');
        
        // 激活当前步骤
        stepElement.classList.add('active');
        progressText.textContent = step.text;
        
        // 更新进度条（前3步占30%）
        const progressPercent = ((elapsedTime + step.duration) / totalDuration) * 30;
        progressFill.style.width = Math.min(progressPercent, 30) + '%';
        
        setTimeout(() => {
            // 完成当前步骤
            if (step.id === 'step_backend') {
                // 后端处理步骤保持激活状态，持续旋转，不标记为完成
                stepElement.classList.add('active');
                stepElement.classList.remove('completed');
                elapsedTime += step.duration;
                currentStep++;
                updateProgressText('后端处理中，请耐心等待...');
                simulateWaitingProgress();
                return;
            }

            stepElement.classList.remove('active');
            stepElement.classList.add('completed');
            
            elapsedTime += step.duration;
            currentStep++;
            
            if (currentStep < steps.length) {
                updateStep();
            } else {
                // 进入“后端处理”等待阶段
                const backendStep = document.getElementById('step_backend');
                if (backendStep) {
                    backendStep.classList.add('active');
                    backendStep.classList.remove('completed');
                }
                updateProgressText('后端处理中，请耐心等待...');
                simulateWaitingProgress();
            }
        }, step.duration);
    }
    
    // 开始第一步
    setTimeout(updateStep, 500);
}

// 更新图片生成进度
function updateImageGenerationProgress(step, currentPage, totalPages) {
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    
    // 一旦进入图片生成阶段，结束“后端处理”旋转并标记完成
    const backendStep = document.getElementById('step_backend');
    if (backendStep) {
        backendStep.classList.remove('active');
        backendStep.classList.add('completed');
    }

    // 图片生成阶段占40%的进度（60%-100%）
    const imageProgress = 60 + (currentPage / totalPages) * 40;
    progressFill.style.width = Math.min(imageProgress, 100) + '%';
    
    progressText.textContent = step;
    
    // 更新步骤4的状态
    const step4 = document.getElementById('step4');
    if (currentPage === totalPages) {
        step4.classList.remove('active');
        step4.classList.add('completed');
    } else {
        step4.classList.add('active');
    }
}

// 更新进度文本
function updateProgressText(text) {
    const progressText = document.getElementById('progressText');
    if (progressText) {
        if (text && text.indexOf('后端处理') !== -1) {
            progressText.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 后端处理中，请耐心等待...';
        } else {
            progressText.textContent = text;
        }
    }
}

// 完成特定步骤
function completeStep(stepId) {
    const stepElement = document.getElementById(stepId);
    if (stepElement) {
        stepElement.classList.remove('active');
        stepElement.classList.add('completed');
    }
}

// 模拟等待后端响应的进度
function simulateWaitingProgress() {
    const progressFill = document.getElementById('progressFill');
    let currentProgress = 30;
    const targetProgress = 60;
    
    function incrementProgress() {
        if (currentProgress < targetProgress) {
            currentProgress += 0.5; // 每次增加0.5%
            progressFill.style.width = currentProgress + '%';
            setTimeout(incrementProgress, 100); // 每100ms增加一次
        }
    }
    
    // 开始缓慢增加进度
    setTimeout(incrementProgress, 500);
}

// 模拟图片生成进度
function simulateImageGeneration(totalPages, callback) {
    let currentPage = 0;
    
    // 根据图片数量动态调整时间
    // 经验数据：实际处理时间约为 8秒 + 每页6秒
    const baseTime = 8000; // 基础处理时间8秒
    const perPageTime = 6000; // 每页6秒
    const estimatedTotalTime = baseTime + (totalPages - 1) * perPageTime;
    
    // 计算每页的时间分配
    const coverPageTime = Math.min(8000, estimatedTotalTime * 0.3); // 首页最多8秒
    const contentPageTime = Math.max(3000, (estimatedTotalTime - coverPageTime) / (totalPages - 1)); // 每页内容页时间
    
    console.log(`预计总时间: ${estimatedTotalTime}ms, 首页: ${coverPageTime}ms, 每页内容: ${contentPageTime}ms`);
    
    function generateNextPage() {
        if (currentPage === 0) {
            // 生成首页
            updateImageGenerationProgress('正在生成首页...', currentPage, totalPages);
            setTimeout(() => {
                currentPage++;
                updateImageGenerationProgress('首页生成完成', currentPage, totalPages);
                setTimeout(generateNextPage, 500);
            }, coverPageTime);
        } else if (currentPage < totalPages) {
            // 生成内容页
            updateImageGenerationProgress(`正在生成内容页第${currentPage}页...`, currentPage, totalPages);
            setTimeout(() => {
                currentPage++;
                updateImageGenerationProgress(`内容页第${currentPage-1}页生成完成`, currentPage, totalPages);
                setTimeout(generateNextPage, 500);
            }, contentPageTime);
        } else {
            // 所有页面生成完成
            updateImageGenerationProgress('所有图片生成完成！', currentPage, totalPages);
            setTimeout(callback, 1000);
        }
    }
    
    generateNextPage();
}

/**
 * 显示头像裁剪弹窗
 */
function showCropModal(file) {
    const modal = document.getElementById('avatarCropModal');
    const cropImage = document.getElementById('cropImage');
    const slider = document.getElementById('cropSizeSlider');
    const sizeValue = document.getElementById('cropSizeValue');
    
    // 读取图片
    const reader = new FileReader();
    reader.onload = function(e) {
        cropImage.src = e.target.result;
        
        // 图片加载完成后初始化裁剪数据
        cropImage.onload = function() {
            const img = new Image();
            img.src = e.target.result;
            img.onload = function() {
                // 计算初始缩放比例，让短边填满300px
                const containerSize = 300;
                const scale = Math.max(containerSize / img.width, containerSize / img.height);
                
                cropData = {
                    image: img,
                    scale: scale,
                    x: 0,
                    y: 0,
                    originalWidth: img.width,
                    originalHeight: img.height
                };
                
                // 设置滑块初始值
                slider.value = scale;
                sizeValue.textContent = Math.round(scale * 100) + '%';
                
                // 应用初始变换
                updateCropTransform();
            };
        };
    };
    reader.readAsDataURL(file);
    
    modal.style.display = 'flex';
    
    // 设置事件监听
    setupCropEventListeners();
}

/**
 * 关闭头像裁剪弹窗
 */
function closeCropModal() {
    const modal = document.getElementById('avatarCropModal');
    modal.style.display = 'none';
    
    // 清理数据
    cropData = {
        image: null,
        scale: 1,
        x: 0,
        y: 0,
        originalWidth: 0,
        originalHeight: 0
    };
}

/**
 * 设置裁剪事件监听
 */
function setupCropEventListeners() {
    const slider = document.getElementById('cropSizeSlider');
    const cropPreview = document.getElementById('cropPreview');
    const sizeValue = document.getElementById('cropSizeValue');
    
    // 滑块事件
    slider.addEventListener('input', function() {
        cropData.scale = parseFloat(this.value);
        sizeValue.textContent = Math.round(cropData.scale * 100) + '%';
        updateCropTransform();
    });
    
    // 拖拽事件
    let isDragging = false;
    let startX = 0;
    let startY = 0;
    let startCropX = 0;
    let startCropY = 0;
    
    cropPreview.addEventListener('mousedown', function(e) {
        isDragging = true;
        startX = e.clientX;
        startY = e.clientY;
        startCropX = cropData.x;
        startCropY = cropData.y;
        
        e.preventDefault();
    });
    
    document.addEventListener('mousemove', function(e) {
        if (isDragging) {
            const deltaX = e.clientX - startX;
            const deltaY = e.clientY - startY;
            
            cropData.x = startCropX + deltaX;
            cropData.y = startCropY + deltaY;
            
            updateCropTransform();
        }
    });
    
    document.addEventListener('mouseup', function() {
        isDragging = false;
    });
    
    // 触摸事件支持
    cropPreview.addEventListener('touchstart', function(e) {
        isDragging = true;
        const touch = e.touches[0];
        startX = touch.clientX;
        startY = touch.clientY;
        startCropX = cropData.x;
        startCropY = cropData.y;
        
        e.preventDefault();
    });
    
    document.addEventListener('touchmove', function(e) {
        if (isDragging) {
            const touch = e.touches[0];
            const deltaX = touch.clientX - startX;
            const deltaY = touch.clientY - startY;
            
            cropData.x = startCropX + deltaX;
            cropData.y = startCropY + deltaY;
            
            updateCropTransform();
        }
        e.preventDefault();
    });
    
    document.addEventListener('touchend', function() {
        isDragging = false;
    });
}

/**
 * 更新裁剪变换
 */
function updateCropTransform() {
    const cropImage = document.getElementById('cropImage');
    const containerSize = 300;
    
    // 计算图片显示尺寸
    const displayWidth = cropData.originalWidth * cropData.scale;
    const displayHeight = cropData.originalHeight * cropData.scale;
    
    // 计算居中偏移
    const centerX = (containerSize - displayWidth) / 2;
    const centerY = (containerSize - displayHeight) / 2;
    
    // 应用变换
    cropImage.style.width = displayWidth + 'px';
    cropImage.style.height = displayHeight + 'px';
    cropImage.style.transform = `translate(${centerX + cropData.x}px, ${centerY + cropData.y}px)`;
}

/**
 * 确认裁剪
 */
function confirmCrop() {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    
    // 设置画布尺寸为正方形
    const outputSize = 200;
    canvas.width = outputSize;
    canvas.height = outputSize;
    
    // 计算裁剪区域
    const containerSize = 300;
    const displayWidth = cropData.originalWidth * cropData.scale;
    const displayHeight = cropData.originalHeight * cropData.scale;
    
    const centerX = (containerSize - displayWidth) / 2;
    const centerY = (containerSize - displayHeight) / 2;
    
    const cropX = centerX + cropData.x;
    const cropY = centerY + cropData.y;
    
    // 计算源图片中的裁剪区域
    const sourceX = -cropX / cropData.scale;
    const sourceY = -cropY / cropData.scale;
    const sourceWidth = containerSize / cropData.scale;
    const sourceHeight = containerSize / cropData.scale;
    
    // 绘制裁剪后的图片
    ctx.drawImage(
        cropData.image,
        sourceX, sourceY, sourceWidth, sourceHeight,
        0, 0, outputSize, outputSize
    );
    
    // 转换为base64
    const croppedDataUrl = canvas.toDataURL('image/jpeg', 0.8);
    
    // 检查压缩后的大小
    const compressedSize = (croppedDataUrl.length * 3) / 4;
    
    if (compressedSize > 500 * 1024) {
        const furtherCompressedDataUrl = canvas.toDataURL('image/jpeg', 0.6);
        saveAvatar(furtherCompressedDataUrl);
        displayAvatar(furtherCompressedDataUrl);
    } else {
        saveAvatar(croppedDataUrl);
        displayAvatar(croppedDataUrl);
    }
    
    showNotification('头像裁剪成功！', 'success');
    closeCropModal();
}

/**
 * 生成创作灵感内容
 */
function generateInspirationContent(inspirationType) {
    currentInspirationType = inspirationType;
    
    // 检查API密钥输入框是否为空
    const apiKeyInput = document.getElementById('api_key');
    const apiKey = apiKeyInput ? apiKeyInput.value.trim() : '';
    
    // 如果输入框为空，必须弹窗
    if (!apiKey) {
        showApiKeyModal();
        return;
    }
    
    // 检查是否已有验证过的API密钥
    const storedApiKey = localStorage.getItem('deepseek_api_key');
    if (storedApiKey && isApiKeyValid && storedApiKey === apiKey) {
        // 直接生成内容
        generateInspirationWithApiKey(storedApiKey);
    } else {
        // 显示API密钥输入弹窗
        showApiKeyModal();
    }
}

/**
 * 显示API密钥输入弹窗
 */
function showApiKeyModal(mode = 'inspiration') {
    modalMode = mode;
    const modal = document.getElementById('apiKeyModal');
    const modalApiKey = document.getElementById('modal_api_key');
    const modalTitle = modal.querySelector('.modal-header h3');
    const modalDescription = modal.querySelector('.modal-description p');
    const modalConfirmBtn = document.getElementById('modalConfirmBtn');
    
    // 根据模式设置不同的文案
    if (mode === 'generate') {
        modalTitle.textContent = '输入API密钥';
        modalDescription.textContent = '为了生成图片内容，需要您提供DeepSeek API密钥';
        modalConfirmBtn.innerHTML = '<i class="fas fa-sparkles"></i> 开始生成';
    } else {
        modalTitle.textContent = '输入API密钥';
        modalDescription.textContent = '为了生成创作灵感内容，需要您提供DeepSeek API密钥';
        modalConfirmBtn.innerHTML = '<i class="fas fa-sparkles"></i> 开始生成灵感';
    }
    
    // 优先从主表单获取API密钥，其次从localStorage获取
    const mainApiKeyInput = document.getElementById('api_key');
    const mainApiKey = mainApiKeyInput ? mainApiKeyInput.value.trim() : '';
    const storedApiKey = localStorage.getItem('deepseek_api_key');
    
    if (mainApiKey) {
        // 如果主表单有值，使用主表单的值
        modalApiKey.value = mainApiKey;
        console.log('从主表单获取API密钥');
    } else if (storedApiKey) {
        // 否则使用存储的值
        modalApiKey.value = storedApiKey;
        console.log('从localStorage获取API密钥');
    }
    
    // 添加输入事件监听，实时同步到主表单
    modalApiKey.addEventListener('input', function() {
        const mainApiKeyInput = document.getElementById('api_key');
        if (mainApiKeyInput) {
            mainApiKeyInput.value = this.value;
        }
    });
    
    modal.style.display = 'flex';
    modalApiKey.focus();
}

/**
 * 关闭API密钥输入弹窗
 */
function closeApiKeyModal() {
    const modal = document.getElementById('apiKeyModal');
    modal.style.display = 'none';
    
    // 重置状态
    modalApiKeyValid = false;
    document.getElementById('modalConfirmBtn').disabled = true;
    document.getElementById('modalApiKeyStatus').innerHTML = '';
    document.getElementById('modalApiKeyStatus').className = '';
}

/**
 * 切换弹窗中API密钥的显示/隐藏
 */
function toggleModalApiKeyVisibility() {
    const input = document.getElementById('modal_api_key');
    const button = document.querySelector('.toggle-visibility-modal i');
    
    if (input.type === 'password') {
        input.type = 'text';
        button.className = 'fas fa-eye-slash';
    } else {
        input.type = 'password';
        button.className = 'fas fa-eye';
    }
}

/**
 * 验证弹窗中的API密钥
 */
async function validateModalApiKey() {
    const apiKeyInput = document.getElementById('modal_api_key');
    const apiKey = apiKeyInput.value.trim();
    const validateBtn = document.querySelector('.validate-key-modal');
    const statusDiv = document.getElementById('modalApiKeyStatus');
    const confirmBtn = document.getElementById('modalConfirmBtn');
    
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
            modalApiKeyValid = true;
            statusDiv.className = 'api-key-status-modal success';
            statusDiv.innerHTML = `
                <i class="fas fa-check-circle"></i>
                ${data.message}
            `;
            confirmBtn.disabled = false;
            showNotification('API密钥验证成功！', 'success');
            
            // 保存API密钥到localStorage
            saveApiKey(apiKey);
            isApiKeyValid = true;
            
            // 自动填入主表单的API密钥输入框
            const mainApiKeyInput = document.getElementById('api_key');
            if (mainApiKeyInput) {
                mainApiKeyInput.value = apiKey;
                console.log('API密钥已同步到主表单');
            }
        } else {
            modalApiKeyValid = false;
            statusDiv.className = 'api-key-status-modal error';
            statusDiv.innerHTML = `
                <i class="fas fa-exclamation-circle"></i>
                ${data.message}
            `;
            confirmBtn.disabled = true;
            showNotification(data.message, 'error');
        }
    } catch (error) {
        modalApiKeyValid = false;
        statusDiv.className = 'api-key-status-modal error';
        statusDiv.innerHTML = `
            <i class="fas fa-exclamation-circle"></i>
            网络错误，请稍后重试
        `;
        confirmBtn.disabled = true;
        showNotification('网络错误，请稍后重试', 'error');
    } finally {
        // 恢复按钮状态
        validateBtn.innerHTML = '<i class="fas fa-check"></i> 验证';
        validateBtn.disabled = false;
    }
}

/**
 * 确认API密钥并生成内容
 */
async function confirmApiKeyAndGenerate() {
    if (!modalApiKeyValid) {
        showNotification('请先验证API密钥', 'warning');
        return;
    }
    
    const apiKey = document.getElementById('modal_api_key').value.trim();
    closeApiKeyModal();
    
    // 无论哪种模式，都要同步API密钥到主表单并保存
    const mainApiKeyInput = document.getElementById('api_key');
    if (mainApiKeyInput) {
        mainApiKeyInput.value = apiKey;
        console.log('API密钥已同步到主表单:', apiKey.substring(0, 10) + '...');
    }
    
    // 保存API密钥到localStorage
    saveApiKey(apiKey);
    isApiKeyValid = true;
    
    // 根据模式执行不同的操作
    if (modalMode === 'generate') {
        // 直接执行表单提交，避免递归调用
        await performFormSubmission();
    } else {
        // 生成灵感内容
        generateInspirationWithApiKey(apiKey);
    }
}

/**
 * 使用API密钥生成灵感内容
 */
async function generateInspirationWithApiKey(apiKey) {
    // 显示灵感生成进度弹窗
    showInspirationProgressModal();
    
    // 创建AbortController用于取消请求
    currentInspirationController = new AbortController();
    
    // 开始实时进度更新
    const progressController = startRealTimeProgress();
    
    try {
        const response = await fetch('/generate_inspiration', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                inspiration_type: currentInspirationType,
                api_key: apiKey
            }),
            signal: currentInspirationController.signal
        });
        
        const data = await response.json();
        
        // 停止进度更新
        progressController.stop();
        
        if (data.success) {
            // 立即显示完成状态
            updateInspirationProgress(100, '生成完成！');
            updateInspirationProgressSteps(3); // 完成所有步骤
            
            setTimeout(() => {
                hideInspirationProgressModal();
                // 填充表单
                fillInspirationTemplate(data.main_title, data.subtitle, data.body_text);
                showNotification('创作灵感生成成功！', 'success');
            }, 500);
        } else {
            hideInspirationProgressModal();
            showNotification(data.message || '生成失败，请稍后重试', 'error');
        }
    } catch (error) {
        console.error('生成灵感内容失败:', error);
        progressController.stop();
        
        // 检查是否是用户取消的请求
        if (error.name === 'AbortError') {
            console.log('用户取消了灵感生成请求');
            showNotification('已取消灵感生成', 'info');
        } else {
            showNotification('网络错误，请稍后重试', 'error');
        }
        
        hideInspirationProgressModal();
    } finally {
        currentInspirationController = null;
    }
}

/**
 * 填充灵感模板到表单
 */
function fillInspirationTemplate(title, subtitle, content) {
    const mainTitleInput = document.getElementById('main_title');
    const subtitleInput = document.getElementById('subtitle');
    const bodyTextInput = document.getElementById('body_text');
    
    // 验证副标题长度，如果超过10个字则截断
    let processedSubtitle = subtitle;
    if (subtitle && subtitle.length > 10) {
        processedSubtitle = subtitle.substring(0, 10);
        console.log('副标题超过10个字，已截断:', subtitle, '->', processedSubtitle);
    }
    
    // 填充内容
    mainTitleInput.value = title;
    subtitleInput.value = processedSubtitle;
    bodyTextInput.value = content;
    
    // 添加填充动画效果
    mainTitleInput.style.background = 'rgba(102, 126, 234, 0.1)';
    subtitleInput.style.background = 'rgba(102, 126, 234, 0.1)';
    bodyTextInput.style.background = 'rgba(102, 126, 234, 0.1)';
    
    setTimeout(() => {
        mainTitleInput.style.background = 'white';
        subtitleInput.style.background = 'white';
        bodyTextInput.style.background = 'white';
    }, 1000);
    
    // 滚动到表单区域
    mainTitleInput.scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
    
    showNotification(`已生成"${currentInspirationType}"的创作灵感！`, 'success');
}

/**
 * 显示灵感生成进度弹窗
 */
function showInspirationProgressModal() {
    // 创建进度弹窗HTML
    const progressModalHTML = `
        <div class="inspiration-progress-modal" id="inspirationProgressModal">
            <div class="modal-overlay"></div>
            <div class="modal-container">
                <div class="modal-header">
                    <h3>AI创作中</h3>
                    <div class="progress-icon">
                        <i class="fas fa-sparkles" style="animation: spin 2s linear infinite; color: #667eea;"></i>
                    </div>
                </div>
                <div class="modal-content">
                    <div class="progress-description">
                        <i class="fas fa-magic"></i>
                        <p>正在为您生成<span id="inspirationTypeName">${currentInspirationType}</span>的创作灵感...</p>
                    </div>
                    <div class="progress-steps-vertical">
                        <div class="step" id="step1">
                            <div class="step-icon">
                                <i class="fas fa-lightbulb"></i>
                            </div>
                            <div class="step-content">
                                <div class="step-text">分析主题</div>
                                <div class="step-status"></div>
                            </div>
                        </div>
                        <div class="step" id="step2">
                            <div class="step-icon">
                                <i class="fas fa-edit"></i>
                            </div>
                            <div class="step-content">
                                <div class="step-text">生成内容</div>
                                <div class="step-status"></div>
                            </div>
                        </div>
                        <div class="step" id="step3">
                            <div class="step-icon">
                                <i class="fas fa-check"></i>
                            </div>
                            <div class="step-content">
                                <div class="step-text">优化完成</div>
                                <div class="step-status"></div>
                            </div>
                        </div>
                    </div>
                    <div class="progress-bar-container">
                        <div class="progress-bar">
                            <div class="progress-fill" id="inspirationProgressFill"></div>
                        </div>
                        <div class="progress-text" id="inspirationProgressText">0%</div>
                    </div>
                    <div class="progress-actions">
                        <button type="button" class="progress-cancel-btn" onclick="cancelInspirationGeneration()">
                            <i class="fas fa-times"></i>
                            取消生成
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // 添加到页面
    document.body.insertAdjacentHTML('beforeend', progressModalHTML);
}

/**
 * 隐藏灵感生成进度弹窗
 */
function hideInspirationProgressModal() {
    const modal = document.getElementById('inspirationProgressModal');
    if (modal) {
        modal.remove();
    }
}

/**
 * 更新灵感生成进度
 */
function updateInspirationProgress(percentage, text) {
    const progressFill = document.getElementById('inspirationProgressFill');
    const progressText = document.getElementById('inspirationProgressText');
    
    if (progressFill) {
        progressFill.style.width = percentage + '%';
    }
    if (progressText) {
        progressText.textContent = text || percentage + '%';
    }
}

/**
 * 开始实时进度更新
 */
function startRealTimeProgress() {
    let progress = 0;
    let isRunning = true;
    let startTime = Date.now();
    
    // 初始状态
    updateInspirationProgress(0, '开始生成...');
    updateInspirationProgressSteps(0);
    
    const progressInterval = setInterval(() => {
        if (!isRunning) {
            clearInterval(progressInterval);
            return;
        }
        
        const elapsed = Date.now() - startTime;
        const elapsedSeconds = elapsed / 1000;
        
        // 根据时间动态调整进度
        if (elapsedSeconds < 2) {
            // 前2秒：分析主题阶段
            progress = Math.min(25, (elapsedSeconds / 2) * 25);
            updateInspirationProgress(progress, '分析主题中...');
            updateInspirationProgressSteps(0);
        } else if (elapsedSeconds < 8) {
            // 2-8秒：生成内容阶段
            progress = 25 + Math.min(60, ((elapsedSeconds - 2) / 6) * 60);
            updateInspirationProgress(progress, '生成内容中...');
            updateInspirationProgressSteps(1);
        } else if (elapsedSeconds < 15) {
            // 8-15秒：优化内容阶段
            progress = 85 + Math.min(10, ((elapsedSeconds - 8) / 7) * 10);
            updateInspirationProgress(progress, '优化内容中...');
            updateInspirationProgressSteps(2);
        } else {
            // 15秒后：等待完成
            progress = Math.min(95, 85 + ((elapsedSeconds - 15) / 10) * 10);
            updateInspirationProgress(progress, '即将完成...');
            updateInspirationProgressSteps(2);
        }
    }, 100); // 每100ms更新一次
    
    return {
        stop: () => {
            isRunning = false;
            clearInterval(progressInterval);
        }
    };
}

/**
 * 更新进度步骤状态（图片生成用）
 */
function updateProgressSteps(activeStep) {
    const stepElements = document.querySelectorAll('.progress-steps-vertical .step');
    stepElements.forEach((step, index) => {
        step.classList.remove('active', 'completed');
        if (index < activeStep) {
            step.classList.add('completed');
        } else if (index === activeStep) {
            step.classList.add('active');
        }
    });
}

/**
 * 更新灵感生成进度步骤状态
 */
function updateInspirationProgressSteps(activeStep) {
    const stepElements = document.querySelectorAll('.inspiration-progress-modal .progress-steps-vertical .step');
    stepElements.forEach((step, index) => {
        step.classList.remove('active', 'completed');
        if (index < activeStep) {
            step.classList.add('completed');
        } else if (index === activeStep) {
            step.classList.add('active');
        }
    });
}

/**
 * 取消图片生成
 */
function cancelImageGeneration() {
    console.log('用户点击了取消图片生成按钮');
    
    // 取消正在进行的网络请求
    if (currentFetchController) {
        console.log('正在取消网络请求...');
        currentFetchController.abort();
        currentFetchController = null;
    }
    
    // 停止生成状态
    isGenerating = false;
    
    // 隐藏进度弹窗
    hideProgressModal();
    
    // 恢复生成按钮状态
    const generateBtn = document.getElementById('generateBtn');
    if (generateBtn) {
        generateBtn.classList.remove('loading');
        generateBtn.disabled = false;
    }
    
    showNotification('已取消图片生成', 'info');
}

/**
 * 显示自定义创作灵感弹窗
 */
function showCustomInspirationModal() {
    const modal = document.getElementById('customInspirationModal');
    modal.style.display = 'flex';
    
    // 聚焦到输入框
    setTimeout(() => {
        document.getElementById('customTopic').focus();
    }, 100);
}

/**
 * 关闭自定义创作灵感弹窗
 */
function closeCustomInspirationModal() {
    const modal = document.getElementById('customInspirationModal');
    modal.style.display = 'none';
    
    // 清空输入框
    document.getElementById('customTopic').value = '';
}

/**
 * 确认自定义创作灵感
 */
function confirmCustomInspiration() {
    const customTopic = document.getElementById('customTopic').value.trim();
    
    if (!customTopic) {
        showNotification('请输入创作主题', 'error');
        return;
    }
    
    if (customTopic.length > 20) {
        showNotification('主题不能超过20个字符', 'error');
        return;
    }
    
    // 关闭自定义弹窗
    closeCustomInspirationModal();
    
    // 设置当前灵感类型为自定义主题
    currentInspirationType = customTopic;
    
    // 检查API密钥并开始生成
    const mainApiKey = document.getElementById('api_key').value.trim();
    const storedApiKey = localStorage.getItem('deepseek_api_key');
    const apiKey = mainApiKey || storedApiKey;
    
    console.log('自定义创作 - 主表单API密钥:', mainApiKey ? '已存在' : '不存在');
    console.log('自定义创作 - 存储的API密钥:', storedApiKey ? '已存在' : '不存在');
    console.log('自定义创作 - 最终API密钥:', apiKey ? '已存在' : '不存在');
    console.log('自定义创作 - 当前灵感类型:', currentInspirationType);
    
    if (!apiKey || apiKey.length === 0) {
        console.log('自定义创作 - 显示API密钥弹窗');
        showApiKeyModal('inspiration');
    } else {
        console.log('自定义创作 - 直接生成灵感');
        generateInspirationWithApiKey(apiKey);
    }
}

/**
 * 取消灵感生成
 */
function cancelInspirationGeneration() {
    console.log('用户点击了取消灵感生成按钮');
    
    // 取消正在进行的网络请求
    if (currentInspirationController) {
        console.log('正在取消灵感生成请求...');
        currentInspirationController.abort();
        currentInspirationController = null;
    }
    
    // 隐藏进度弹窗
    hideInspirationProgressModal();
    
    showNotification('已取消灵感生成', 'info');
}
