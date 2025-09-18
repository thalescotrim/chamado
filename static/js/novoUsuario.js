// <!-- SPINNER -->
    const form = document.getElementById('registro-form');
    const spinner = document.getElementById('spinner-overlay');

    form.addEventListener('submit', function (e) {
      const senha = document.getElementById('senha').value;
      const confirmar = document.getElementById('confirmarsenha').value;

      if (senha !== confirmar) {
        e.preventDefault();
        // Exibe uma flash message manualmente
        const flash = document.createElement("div");
        flash.className = "toast erro";
        flash.innerText = "As senhas não são iguais, verifique-as!";
        document.querySelector(".login-box").insertBefore(flash, document.querySelector("h2"));

        setTimeout(() => {
          flash.classList.add('fade-out');
          setTimeout(() => flash.remove(), 500);
        }, 4000);
        return;
      }

      // Mostra spinner e envia
      e.preventDefault();
      spinner.style.display = 'flex';
      setTimeout(() => {
        form.submit();
      }, 3000);
    });


// SUMIR MENSAGEM
    setTimeout(() => {
      const msg = document.getElementById('mensagem-flash');
      if (msg) {
        msg.classList.add('fade-out');
        setTimeout(() => msg.remove(), 500);
      }
    }, 4000);


// CELULAR
      const input = document.getElementById('telefone_pessoal');
      const button = document.querySelector('button[type="submit"]');

      // Máscara de telefone
      input.addEventListener('input', function (e) {
          let v = e.target.value;
          v = v.replace(/\D/g, '');

          if (v.length > 11) v = v.slice(0, 11);

          if (v.length > 6) {
              v = v.replace(/^(\d{2})(\d{5})(\d{0,4}).*/, '($1) $2-$3');
          } else if (v.length > 2) {
              v = v.replace(/^(\d{2})(\d{0,5})/, '($1) $2');
          } else if (v.length > 0) {
              v = v.replace(/^(\d{0,2})/, '($1');
          }

          e.target.value = v;
      });

      // Validação no clique do botão
      button.addEventListener('click', function (e) {
          const numero = input.value.replace(/\D/g, '');

          if (numero.length < 11) {
              e.preventDefault(); // impede o envio
              alert('Digite um número de telefone válido contendo 11 números.');
              input.focus();
          }
      });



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

      function applyTheme(name){
        const theme = THEMES[name];
        if(!theme) return;
        Object.keys(theme).forEach(varName => {
          root.style.setProperty(varName, theme[varName]);
        });
        localStorage.setItem('site-theme', name);
      }

      // Carrega tema salvo
      const saved = localStorage.getItem('site-theme') || 'blue';
      applyTheme(saved);

      // Abre/fecha painel
      themeToggle.addEventListener('click', () => {
        panel.classList.toggle('open');
        panel.setAttribute('aria-hidden', !panel.classList.contains('open'));
      });

      // Fecha ao clicar fora
      document.addEventListener('click', (e) => {
        if(!panel.contains(e.target) && !themeToggle.contains(e.target)){
          panel.classList.remove('open');
          panel.setAttribute('aria-hidden','true');
        }
      });

      // Clica no swatch
      document.querySelectorAll('.theme-swatch').forEach(el => {
        el.addEventListener('click', () => {
          const t = el.dataset.theme;
          applyTheme(t);
          el.animate([{ transform: 'scale(0.92)' }, { transform: 'scale(1)' }], { duration:160 });
        });
      });

    })();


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


 //SOBREPOSIÇÃO GUIA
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

  function fecharGuia() {
      document.getElementById('helpPopup').style.display = "none";
      document.getElementById('helpOverlay').classList.add('hidden');
  }
