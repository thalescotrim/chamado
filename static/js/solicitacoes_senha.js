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


        function confirmarExclusao() {
            return confirm('Deseja excluir esse solicitação ?');
        }


// SPINNER
    const form = document.getElementById('login-form');
    const spinner = document.getElementById('spinner-overlay');

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      spinner.style.display = 'flex';
      requestAnimationFrame(() => {
        setTimeout(() => {
          form.submit();
        }, 3000);
      });
    });


// EXIBE SOLICITACAO COMPLETA
      function solicitacaoSenha(id, usuario, celular, data, motivo) {
          document.getElementById('modal-id').innerText = id;
          document.getElementById('modal-usuario').innerText = usuario;
          document.getElementById('modal-celular').innerText = celular;
          document.getElementById('modal-data').innerText = data;
          document.getElementById('modal-motivo').innerHTML = motivo;

          document.getElementById('modalSolicitacao').classList.remove('hidden');
      }

      function fecharModalSolicitacao() {
          document.getElementById('modalSolicitacao').classList.add('hidden');
      }
