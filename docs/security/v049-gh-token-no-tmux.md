---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 545a4f036c0d51422b422ece87a0ad99264aeab5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590)

Etapa E1.2829, primeira rodada, diff inteiro contra a `develop` (base `573b5309`): `scripts/jarvis-forge`, `tests/test_jarvis_forge_gh_token.py`, `bin/forge-testes` (só listas de testes), `tests/mutantes/v049-limpeza-jarvis-forge.json` (o `de` do mutante segue a linha nova) e o fragmento `changelog.d`. Modelo de ameaças: `docs/security/ameacas/v049-jarvis-forge-gh-token-no-tmux.md`.

Gatilhos: credencial (token do gh), escopo de permissão da conta, processo filho de terceiros.

afrouxamento real: não. Nenhuma regra, hook ou invariante muda; `bin/forge-testes` só ganha o teste novo nas listas.

CI do head `545a4f03`: todos os checks concluídos e verdes (suíte 10/10, mutação das specs do diff, instalação, catraca), fora `bateria (espera parecer)`, que espera este parecer. Rodados aqui: `tests.test_jarvis_forge_gh_token` e `tests.test_jarvis_forge_limpeza`, 31 testes, OK.

## Mitigações conferidas
- **M1 (A1)**: o token só entra no ambiente do `claude` por prefixo (`scripts/jarvis-forge:409`) e do `gh api` (`:398`, `:400`); a variável `gh_token` nunca é exportada e o argv do `tmux` (`:367`) não muda. Teste: `test_sessao_nova_so_o_claude_recebe_o_token_do_login_e_nao_o_do_servidor` e `test_dev_e_sem_tmux_leem_no_proprio_processo_sem_argv`. Cumprida.
- **M4 (A4)**: o `unset` de `:19` roda antes de qualquer filho; abertura (`:350-360`), `claude plugin list`, `pgrep` e `limpar_ao_fechar` (`:411`, depois do `unset gh_token` de `:410`) rodam sem token. Teste: `test_filhos_da_primeira_passada_nao_herdam_o_token_do_terminal` e o caso do servidor com token velho. Cumprida.
- **M6 (A6)**: consulta `permissions.admin` no repositório do origin só com token válido e só na abertura nova (`:396-405`); avisa com a conta saneada (`tr -cd`), sem o token, e não barra; falha da consulta dá a linha "não conferi". A conta vem de `gh api user` só para a mensagem, não para portão. Teste: `test_admin_avisa_com_a_conta_e_nunca_barra`. Cumprida; ressalva de visibilidade no A2 abaixo.
- **M7 (A7)**: o `unset` global de `:19` cobre os quatro nomes do modelo e vale também na reentrada, que herda o ambiente do servidor tmux; o `gh auth token` de `:390` roda sem eles, o que equivale ao `env -u` pedido. Nada volta a definir `GH_TOKEN` entre `:19` e `:388`. Teste: caso `STUB_SERVIDOR_GH="velho"`, o `claude` recebe a sentinela. Cumprida.
- **M9 (A9)**: só uma linha de 1 a 255 caracteres sem espaço nem controle (`:392`); falha do `gh` zera o valor (`:390`); o aviso não repete a saída. Sonda local da expressão, em `C` e `C.UTF-8`: tab, ESC, espaço, quebra de linha, 256 caracteres e vazio recusados; 255 e um valor comum aceitos. Teste: `test_saida_ruim_do_gh_abre_sem_token_com_aviso_sem_o_valor`. Cumprida.
- **M10 (A10)**: a leitura fica depois do `exec tmux new-session -A` (`:367`); na reanexação o processo de fora vira o cliente tmux e nunca chega a `:388`. Teste: `test_reanexar_a_sessao_aberta_nao_le_o_token`. Cumprida.

**Efeito do `unset` sobre o `GH_TOKEN` exportado à mão.** O `:19` descarta qualquer `GH_TOKEN` do terminal, e o `claude` passa a receber sempre o token do login guardado do `gh`. É consequência necessária de M1, M2 e M7: honrar o valor do terminal na sessão tmux exigiria argv ou ambiente do servidor. O efeito colateral é de privilégio: quem exportava à mão o token do bot com o `gh` logado na própria conta (Admin) passa a abrir a sessão com Admin, só com o aviso de M6. E os textos de reabrir (`:196`, `:208`, `:215`) ainda mandam exportar, o que agora não tem efeito (achado A1).

## Achados
- A1 (recomendado) scripts/jarvis-forge:19 · o unset descarta em silêncio o GH_TOKEN exportado à mão; quem exportava o do bot com o gh logado na conta Admin passa a abrir com Admin, e :196/:208/:215 ainda mandam exportar. Avisar numa linha, sem o valor, quando houve descarte; texto de reabrir ao dono
- A2 (recomendado) scripts/jarvis-forge:401 · o aviso de Admin sai no painel do tmux logo antes de o claude tomar a tela, sem pausa (o sleep 3 de :359 só cobre a defasagem, fora do tmux); pode passar sem ser lido. Pausar 3 s com [ -t 2 ] depois do aviso de Admin ou de token ausente

## Sondas

## Detalhe dos achados
**A1.** Evidência: `scripts/jarvis-forge:19` (descarte), `:196`, `:208`, `:215` (texto que manda exportar), `tests/test_jarvis_forge_gh_token.py:125-129` (o teste fixa o descarte). Caminho: o dono segue a orientação de reabrir com o token do bot exportado, mas o `gh` da estação está logado na conta dele; o Jarvis e os agentes recebem o token Admin, e uma instrução injetada num agente pode mesclar na `main` ou mexer em proteção de branch (A6 do modelo). Severidade: baixa (o aviso de M6 nomeia a conta; a ADR 0009 já pede o `gh` logado no bot). Correção mínima: guardar antes do `unset` só um sinal de presença (nunca o valor) e, se havia `GH_TOKEN` herdado, uma linha "ignorei o GH_TOKEN do ambiente; uso o do login do gh (conta X)"; a troca do texto de reabrir mexe na decisão do dono de 04/12 ("mantém o export com o aviso") e vai a ele pelo Jarvis (`R-DECISAO`). Esforço P. Dono: `forge:devops-engineer`.

**A2.** Evidência: `scripts/jarvis-forge:394` e `:401` emitem o aviso e `:409` abre o `claude` em seguida, sem pausa; `:359` só pausa na primeira passada e só para a defasagem. Caminho: o mesmo de A1; M6 só protege se o dono ler a linha. Severidade: baixa. Correção mínima: depois de emitir o aviso de Admin ou de token ausente, `[ -t 2 ] && sleep 3`, como em `:359`. Esforço P. Dono: `forge:devops-engineer`.

Fora do PR, sem cartão novo: A11 (herdeiros do `claude`) e o `scripts/jarvis` dos projetos seguem como no modelo de ameaças, seção 4.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os dois módulos de teste e uma sonda local da expressão de M9. O tmux real não abre socket no sandbox; o comportamento do `gh auth token` com `GH_TOKEN` no ambiente segue sem conferência com o `gh` real (lacuna do modelo, seção 4), coberto pelo `gh` falso dos testes.
