document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('template-file');
    const step1 = document.getElementById('step1');
    const step2 = document.getElementById('step2');
    const loading = document.getElementById('loading');
    const loadingText = document.getElementById('loading-text');
    const formFields = document.getElementById('form-fields');
    const dynamicForm = document.getElementById('dynamic-form');
    const markerCount = document.getElementById('marker-count');
    const btnReset = document.getElementById('btn-reset');

    let currentTemplateFile = null;
    let extractedFields = [];

    // --- 파일 드래그 앤 드롭 이벤트 ---
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', (e) => {
        let dt = e.dataTransfer;
        let files = dt.files;
        handleFiles(files);
    });

    dropZone.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    // --- 파일 처리 및 API 분석 호출 ---
    async function handleFiles(files) {
        if (files.length === 0) return;
        const file = files[0];
        
        // 확장자 검사
        const validExts = ['.docx', '.xlsx', '.hwpx'];
        const fileName = file.name.toLowerCase();
        if (!validExts.some(ext => fileName.endsWith(ext))) {
            alert('지원하지 않는 파일 형식입니다. (.docx, .xlsx, .hwpx만 가능)');
            return;
        }

        currentTemplateFile = file;
        showLoading('템플릿 구조를 분석 중입니다...');

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || '분석 실패');
            }

            extractedFields = result.fields;
            renderForm(extractedFields);
            
            // UI 트랜지션
            step1.classList.add('hidden');
            step2.classList.remove('hidden');
            
        } catch (error) {
            alert('오류 발생: ' + error.message);
        } finally {
            hideLoading();
        }
    }

    // --- 동적 폼 렌더링 ---
    function renderForm(fields) {
        formFields.innerHTML = '';
        markerCount.textContent = fields.length;

        if (fields.length === 0) {
            formFields.innerHTML = '<p style="color:var(--text-muted); grid-column: 1/-1;">문서에서 마커 {{ }}를 하나도 찾지 못했습니다.</p>';
            return;
        }

        fields.forEach(field => {
            const group = document.createElement('div');
            group.className = 'form-group';
            
            const label = document.createElement('label');
            label.setAttribute('for', `input-${field.key}`);
            label.innerHTML = `${field.key} ${field.is_image ? '<span class="badge-image">이미지 삽입용 빈칸</span>' : ''}`;
            
            group.appendChild(label);

            if (field.is_image) {
                // 이미지 업로드 필드 (커스텀 디자인 적용)
                const wrapper = document.createElement('div');
                wrapper.className = 'file-input-wrapper';
                
                const input = document.createElement('input');
                input.type = 'file';
                input.id = `input-${field.key}`;
                input.name = field.key;
                input.accept = 'image/*';
                input.required = true;
                
                const textSpan = document.createElement('span');
                textSpan.className = 'file-name';
                textSpan.textContent = '클릭하여 이미지 업로드';
                
                input.addEventListener('change', (e) => {
                    if (e.target.files.length > 0) {
                        textSpan.textContent = e.target.files[0].name;
                        textSpan.style.color = 'var(--primary)';
                    }
                });
                
                wrapper.appendChild(input);
                wrapper.appendChild(textSpan);
                group.appendChild(wrapper);
            } else {
                // 일반 텍스트 입력 필드
                const input = document.createElement('input');
                input.type = 'text';
                input.id = `input-${field.key}`;
                input.name = field.key;
                input.className = 'form-input';
                input.placeholder = `${field.key} 입력...`;
                input.required = true;
                group.appendChild(input);
            }

            formFields.appendChild(group);
        });
    }

    // --- 다시 시도 ---
    btnReset.addEventListener('click', () => {
        step2.classList.add('hidden');
        step1.classList.remove('hidden');
        fileInput.value = '';
        currentTemplateFile = null;
        extractedFields = [];
    });

    // --- 폼 제출 (문서 생성 API 호출) ---
    dynamicForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!currentTemplateFile) return;

        showLoading('문서를 생성하고 병합하는 중입니다...');

        const formData = new FormData(dynamicForm);
        // 원본 템플릿 파일도 같이 전송
        formData.append('template', currentTemplateFile);

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const resJson = await response.json();
                throw new Error(resJson.error || '문서 생성 실패');
            }

            // 파일 다운로드 처리
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            
            // Content-Disposition 헤더에서 파일명 추출 시도
            let filename = `완성본_${currentTemplateFile.name}`;
            const disposition = response.headers.get('content-disposition');
            if (disposition && disposition.indexOf('filename=') !== -1) {
                const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                const matches = filenameRegex.exec(disposition);
                if (matches != null && matches[1]) { 
                    filename = matches[1].replace(/['"]/g, '');
                }
            }

            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = downloadUrl;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(downloadUrl);
            document.body.removeChild(a);

            // 완료 후 alert 제거하고 자연스럽게 넘어가기
            // alert('성공적으로 생성 완료되었습니다!');
            
        } catch (error) {
            alert('생성 중 오류 발생: ' + error.message);
        } finally {
            hideLoading();
        }
    });

    // --- 유틸 함수 ---
    function showLoading(text) {
        loadingText.textContent = text;
        loading.classList.remove('hidden');
    }

    function hideLoading() {
        loading.classList.add('hidden');
    }
});
