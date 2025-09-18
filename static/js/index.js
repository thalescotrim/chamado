let currentOpen = null;


// ALTERAR STATUS
function toggleDropdown(id) {
    const clickedDropdown = document.getElementById(`dropdown-${id}`);
    if (currentOpen && currentOpen !== clickedDropdown) {
        currentOpen.classList.add('hidden');
    }
    const isHidden = clickedDropdown.classList.contains('hidden');
    clickedDropdown.classList.toggle('hidden');
    currentOpen = isHidden ? clickedDropdown : null;
}

document.addEventListener('click', function (event) {
    const clickedInside = event.target.closest('.status-dropdown-container');
    if (!clickedInside && currentOpen) {
        currentOpen.classList.add('hidden');
        currentOpen = null;
    }
});



// ESCONDE NOTIFICAÇÃO ATE CLICAR
function toggleNotificationBox() {
    const box = document.getElementById('notification-box');
    const count = document.querySelector('.notification-count');
    if (box) {
        box.classList.toggle('hidden');
    }
    if (count) {
        count.style.display = 'none';
    }
}



// FECHA CAMPO DE NOTIFICAÇÃO ETC...
let timeoutNotificacao = null;

// === TOGGLE DA NOTIFICAÇÃO COM FECHAMENTO INTELIGENTE ===
function toggleNotificationBox() {
    const wrapper = document.querySelector('.notification-wrapper');
    const box = document.getElementById('notification-box');
    const alerta = document.getElementById('perfilAlerta');

    if (!wrapper || !box) return;

    const isVisivel = !box.classList.contains('hidden');

    // Se já está visível, apenas fecha
    if (isVisivel) {
        fecharCaixaNotificacao();
        return;
    }

    // Abrindo agora: fecha o alerta de perfil, se estiver aberto
    if (alerta && !alerta.classList.contains('hidden')) {
        alerta.classList.add('hidden');
        clearTimeout(timeoutPerfil);
        document.removeEventListener('click', handleClickForaPerfil);
    }

    // Mostra a caixa
    box.classList.remove('hidden');

    // Adiciona listener para clicar fora
    setTimeout(() => {
        document.addEventListener('click', handleClickForaNotificacao);
    }, 10);

    // Timeout de 5s para auto-fechamento
    clearTimeout(timeoutNotificacao);
    timeoutNotificacao = setTimeout(() => {
        fecharCaixaNotificacao();
    }, 5000); //5 segundos
}

function handleClickForaNotificacao(event) {
    const wrapper = document.querySelector('.notification-wrapper');
    if (wrapper && !wrapper.contains(event.target)) {
        fecharCaixaNotificacao();
    }
}

function fecharCaixaNotificacao() {
    const box = document.getElementById('notification-box');
    if (box) box.classList.add('hidden');
    document.removeEventListener('click', handleClickForaNotificacao);
    clearTimeout(timeoutNotificacao);
}



let timeoutPerfil = null;

function mostrarMensagemPerfil() {
    const alerta = document.getElementById('perfilAlerta');
    const box = document.getElementById('notification-box');

    if (!alerta) return;

    // Fecha a caixa de notificação, se aberta
    if (box && !box.classList.contains('hidden')) {
        box.classList.add('hidden');
        clearTimeout(timeoutNotificacao);
        document.removeEventListener('click', handleClickForaNotificacao);
    }

    alerta.classList.remove('hidden');

    setTimeout(() => {
        document.addEventListener('click', handleClickForaPerfil);
    }, 10);

    clearTimeout(timeoutPerfil);
    timeoutPerfil = setTimeout(() => {
        fecharMensagemPerfil();
    }, 5000); //5 segundos
}

function handleClickForaPerfil(event) {
    const alerta = document.getElementById('perfilAlerta');
    if (alerta && !alerta.contains(event.target)) {
        fecharMensagemPerfil();
    }
}

function fecharMensagemPerfil() {
    const alerta = document.getElementById('perfilAlerta');
    if (alerta) alerta.classList.add('hidden');
    document.removeEventListener('click', handleClickForaPerfil);
    clearTimeout(timeoutPerfil);
}



// REMOVER NOTIFICAÇÃO
function removerNotificacao(mensagem) {
    fetch("/remover_notificacao", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: "mensagem=" + encodeURIComponent(mensagem)
    }).then(() => {
        location.reload();
    });
}


// EXCLUIR CHAMADO
function confirmarExclusao() {
    return confirm('Deseja excluir o chamado?');
}

setTimeout(() => {
    const mensagem = document.getElementById('mensagem-flash');
    if (mensagem) {
        mensagem.style.display = 'none';
    }
}, 2000);

setInterval(function () {
    window.location.reload();
}, 45000);



// ABRIR CHAMADO
function abrirChamadoCompleto(id, usuario, data, urgencia, status, descricao) {
    document.getElementById('modal-id').innerText = id;
    document.getElementById('modal-usuario').innerText = usuario;
    document.getElementById('modal-data').innerText = data;
    document.getElementById('modal-urgencia').innerText = urgencia;
    document.getElementById('modal-status').innerText = status;
    document.getElementById('modal-descricao').innerHTML = descricao;
    document.getElementById('modalChamado').classList.remove('hidden');
}

function fecharModalChamado() {
    document.getElementById('modalChamado').classList.add('hidden');
}


// TEMA
(function(){
      const THEMES = {
        blue: {
          '--bg1':'#0f2027','--bg2':'#203a43','--bg3':'#2c5364','--bg4':'#0d1b2a',
          '--accent':'#17e6d0','--accent-text':'#012','--card-bg':'rgba(11,29,35,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        purple: {
          '--bg1':'#16001b','--bg2':'#290036','--bg3':'#1a021f','--bg4':'#2b0022ff',
          '--accent':'#5a003ed7','--accent-text':'#fff','--card-bg':'rgba(30,10,30,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        green: {
          '--bg1':'#002424','--bg2':'#003028ff','--bg3':'#144d45ff','--bg4':'#00300fff',
          '--accent':'#00a078ff','--accent-text':'#013','--card-bg':'rgba(2,30,26,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        sunset: {
          '--bg1':'#636363ff','--bg2':'#616161e1','--bg3':'#c5c5c5e8','--bg4':'#777777ff',
          '--accent':'#4d4d4dff','--accent-text':'#ffffffff','--card-bg':'rgba(40, 18, 10, 0.93)','--input-bg':'rgba(92, 92, 92, 0.23)'
        },
        dark: {
          '--bg1':'#07090cff','--bg2':'#191a1dff','--bg3':'#282e2eff','--bg4':'#080b0cff',
          '--accent':'#d1d1d1','--accent-text':'#02102b','--card-bg':'rgba(8,12,14,0.66)','--input-bg':'rgba(255,255,255,0.03)'
        }
      };

    const root = document.documentElement;
    const themeToggle = document.getElementById('themeToggle');
    const panel = document.getElementById('themePanel');

    function applyTheme(name) {
        const theme = THEMES[name];
        if (!theme) return;
        Object.keys(theme).forEach(varName => {
            root.style.setProperty(varName, theme[varName]);
        });
        localStorage.setItem('site-theme', name);
    }

    const saved = localStorage.getItem('site-theme') || 'blue';
    applyTheme(saved);

    if (themeToggle && panel) {
        themeToggle.addEventListener('click', () => {
            panel.classList.toggle('open');
            panel.setAttribute('aria-hidden', !panel.classList.contains('open'));
        });

        document.addEventListener('click', (e) => {
            if (!panel.contains(e.target) && !themeToggle.contains(e.target)) {
                panel.classList.remove('open');
                panel.setAttribute('aria-hidden', 'true');
            }
        });

        document.querySelectorAll('.theme-swatch').forEach(el => {
            el.addEventListener('click', () => {
                const t = el.dataset.theme;
                applyTheme(t);
                el.animate([{ transform: 'scale(0.92)' }, { transform: 'scale(1)' }], { duration: 160 });
            });
        });
    }
})();



// GUIA      
  document.getElementById("helpBtn").addEventListener("click", function (event) {
    event.stopPropagation(); // Evita que o clique no botão feche o popup
    let popup = document.getElementById("helpPopup");
    popup.style.display = popup.style.display === "block" ? "none" : "block";
  });

  // Fecha o popup ao clicar fora dele
  document.addEventListener("click", function (event) {
    const popup = document.getElementById("helpPopup");
    const helpBtn = document.getElementById("helpBtn");

    // Se o popup estiver aberto e o clique for fora do botão e do popup, fecha
    if (popup.style.display === "block" && !helpBtn.contains(event.target) && !popup.contains(event.target)) {
      popup.style.display = "none";
    }
  });

  function fecharGuia() {
    document.getElementById('helpPopup').style.display = "none";
    document.getElementById('helpOverlay').classList.add('hidden');
}



// MODAL TROCAR SENHA OBRIGATÓRIA
   document.addEventListener("DOMContentLoaded", function () {
        var modal = new bootstrap.Modal(document.getElementById('modalTrocarSenha'));
        modal.show();
    });   

   
 // VER SENHA
    function togglePassword() {
      const passwordInput = document.getElementById("senha");
      const eyeIcon = document.getElementById("eye-icon");

      if (passwordInput.type === "password") {
        passwordInput.type = "text";
        eyeIcon.setAttribute("fill", "white"); // muda cor quando ativo
      } else {
        passwordInput.type = "password";
        eyeIcon.setAttribute("fill", "white");
      }
    }

    // VER SENHA TWO
    function togglePasswordTwo() {
      const passwordInput = document.getElementById("confirmarsenha");
      const eyeIcon = document.getElementById("eye-icon");

      if (passwordInput.type === "password") {
        passwordInput.type = "text";
        eyeIcon.setAttribute("fill", "white"); // muda cor quando ativo
      } else {
        passwordInput.type = "password";
        eyeIcon.setAttribute("fill", "white");
      }
    }




    document.addEventListener("DOMContentLoaded", function () {
  const helpBtn = document.getElementById("helpBtn");
  const helpPopup = document.getElementById("helpPopup");
  const helpOverlay = document.getElementById("helpOverlay");

  helpBtn.addEventListener("click", () => {
    helpPopup.style.display = "block";
    helpOverlay.classList.remove("hidden");
  });

  helpOverlay.addEventListener("click", () => {
    helpPopup.style.display = "none";
    helpOverlay.classList.add("hidden");
  });
});