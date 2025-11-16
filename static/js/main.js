document.addEventListener('DOMContentLoaded', function() {
    // 侧边栏切换
    document.getElementById('sidebarCollapse').addEventListener('click', function() {
        const sidebar = document.getElementById('sidebar');
        const content = document.getElementById('content');
        
        sidebar.classList.toggle('active');
        content.classList.toggle('active');
    });
    
    // 初始化所有工具提示
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // 初始化日期选择器
    if (document.querySelector('.date-picker')) {
        flatpickr('.date-picker', {
            dateFormat: 'Y-m-d',
            locale: document.documentElement.lang === 'en' ? 'en' : 'zh'
        });
    }
    
    // 删除按钮事件处理 - 移除全局绑定，改为在具体页面中绑定
    // 避免与页面特定的事件监听器冲突
    
    // 处理移动端侧边栏自动关闭
    function checkWindowWidth() {
        if (window.innerWidth < 768) {
            document.getElementById('sidebar').classList.add('active');
            document.getElementById('content').classList.add('active');
        } else {
            document.getElementById('sidebar').classList.remove('active');
            document.getElementById('content').classList.remove('active');
        }
    }
    
    // 初始检查窗口宽度
    checkWindowWidth();
    
    // 监听窗口大小变化
    window.addEventListener('resize', checkWindowWidth);
    
    // 设置表格排序
    const sortableTables = document.querySelectorAll('.sortable');
    if (sortableTables) {
        sortableTables.forEach(table => {
            const headerCells = table.querySelectorAll('thead th[data-sort]');
            
            headerCells.forEach(th => {
                th.addEventListener('click', function() {
                    const sortBy = this.getAttribute('data-sort');
                    const currentOrder = this.getAttribute('data-order') || 'asc';
                    const newOrder = currentOrder === 'asc' ? 'desc' : 'asc';
                    
                    // 更新排序参数并刷新
                    const url = new URL(window.location);
                    url.searchParams.set('sort_by', sortBy);
                    url.searchParams.set('sort_order', newOrder);
                    window.location.href = url.toString();
                });
            });
        });
    }
    
    // 响应式表格处理
    function handleResponsiveTables() {
        const tables = document.querySelectorAll('.table-responsive table');
        if (window.innerWidth < 768) {
            tables.forEach(table => {
                const headerCells = table.querySelectorAll('thead th');
                const dataCells = table.querySelectorAll('tbody td');
                
                dataCells.forEach((cell, index) => {
                    const headerIndex = index % headerCells.length;
                    cell.setAttribute('data-label', headerCells[headerIndex].textContent);
                });
            });
        }
    }
    
    // 处理响应式表格
    handleResponsiveTables();
}); 