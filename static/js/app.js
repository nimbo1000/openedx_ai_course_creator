// Custom JavaScript for Curriculum Builder

document.addEventListener('DOMContentLoaded', function() {
    console.log('Curriculum Builder loaded');
    
    // Initialize curriculum tree interactions
    initializeCurriculumTree();
});

function initializeCurriculumTree() {
    // Handle content expand/collapse
    document.addEventListener('click', function(e) {
        console.log('Click detected on:', e.target);
        
        if (e.target.closest('.expand-content')) {
            console.log('Expand button clicked');
            e.preventDefault();
            const button = e.target.closest('.expand-content');
            const contentId = button.getAttribute('data-content-id');
            console.log('Content ID:', contentId);
            expandContent(contentId);
        }
        
        if (e.target.closest('.collapse-content')) {
            console.log('Collapse button clicked');
            e.preventDefault();
            const button = e.target.closest('.collapse-content');
            const contentId = button.getAttribute('data-content-id');
            console.log('Content ID:', contentId);
            collapseContent(contentId);
        }
    });
    
    // Handle hierarchy collapse/expand
    document.addEventListener('click', function(e) {
        if (e.target.closest('.collapse-toggle')) {
            const button = e.target.closest('.collapse-toggle');
            const icon = button.querySelector('.collapse-icon');
            
            // Toggle icon rotation
            if (button.classList.contains('collapsed')) {
                icon.style.transform = 'rotate(0deg)';
            } else {
                icon.style.transform = 'rotate(-90deg)';
            }
        }
    });
    
    // Handle topic title clicks to toggle subtopics
    document.addEventListener('click', function(e) {
        if (e.target.closest('.topic-title')) {
            const title = e.target.closest('.topic-title');
            const topicItem = title.closest('.topic-item');
            const subtopics = topicItem.querySelector('.subtopics');
            const toggleButton = topicItem.querySelector('.collapse-toggle');
            
            if (subtopics && toggleButton) {
                // Trigger the collapse toggle
                toggleButton.click();
            }
        }
    });
}

function expandContent(contentId) {
    console.log('Expanding content:', contentId);
    const preview = document.querySelector(`[data-content-id="${contentId}"].content-preview`);
    const full = document.querySelector(`[data-content-id="${contentId}"].content-full`);
    
    console.log('Preview element:', preview);
    console.log('Full element:', full);
    
    if (preview && full) {
        preview.classList.add('d-none');
        full.classList.remove('d-none');
        console.log('Content expanded successfully');
    } else {
        console.log('Could not find elements for content ID:', contentId);
    }
}

function collapseContent(contentId) {
    console.log('Collapsing content:', contentId);
    const preview = document.querySelector(`[data-content-id="${contentId}"].content-preview`);
    const full = document.querySelector(`[data-content-id="${contentId}"].content-full`);
    
    if (preview && full) {
        preview.classList.remove('d-none');
        full.classList.add('d-none');
        console.log('Content collapsed successfully');
    } else {
        console.log('Could not find elements for content ID:', contentId);
    }
}

// Add keyboard navigation support
document.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' || e.key === ' ') {
        const focusedElement = document.activeElement;
        
        if (focusedElement.classList.contains('collapse-toggle') || 
            focusedElement.classList.contains('expand-content') || 
            focusedElement.classList.contains('collapse-content')) {
            e.preventDefault();
            focusedElement.click();
        }
    }
}); 