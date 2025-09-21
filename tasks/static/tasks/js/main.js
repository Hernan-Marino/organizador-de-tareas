// Confirmación mejorada para eliminar
function confirmarEliminacion(titulo) {
    return confirm(`¿Estás seguro de que quieres eliminar la tarea "${titulo}"?`);
}

// Función para mejorar la experiencia del checkbox
document.addEventListener('DOMContentLoaded', function() {
    // Agregar efectos suaves a los botones
    const botones = document.querySelectorAll('button');
    botones.forEach(boton => {
        boton.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        boton.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Limpiar formularios de autenticación
    const inputs = document.querySelectorAll('input[autocomplete="off"]');
    inputs.forEach(input => {
        // Limpiar inmediatamente
        input.value = '';
        
        // Limpiar cuando el usuario hace focus
        input.addEventListener('focus', function() {
            this.value = '';
        });
        
        // Prevenir autocompletado
        input.addEventListener('input', function() {
            this.setAttribute('autocomplete', 'off');
        });
    });
    
    // Forzar limpieza después de cargar la página
    setTimeout(() => {
        inputs.forEach(input => {
            input.value = '';
        });
    }, 50);
});