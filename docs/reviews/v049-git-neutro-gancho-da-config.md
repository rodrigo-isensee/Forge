---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 7653600c4856331b24c0364ba9db0afea627c657
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-git-neutro-gancho-da-config (PR 1725, E1.3830)

## Achados
- A1 (bloqueante) bin/forge-check:13352 · A mensagem nova interpola `{quais}` direto na f-string e reprova `test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador` (CI, parte 3/10; reproduzido aqui). Use `{sem_controle(quais)}`.
- A2 (bloqueante) tests/test_git_neutro.py:287 · `versao_do_git` chama o git sem `env=` do ponto único e reprova `test_nenhum_modulo_roda_git_sem_o_ponto_unico` (CI, parte 6/10; reproduzido aqui). Passe `env=env_limpo()`.
- A3 (recomendado) bin/forge-check:12173 · Submódulo fora do sparse-checkout (pasta ausente, `status` limpo) conta como não conferido e recusa a cópia; a mensagem pede pasta vazia sem dizer que ela falta. Aceite a pasta ausente ou diga isso na mensagem.

## Sondas
- S1 · `python3 -m unittest tests.test_forge.SaidaSanitizada.test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador` · espera: OK · obtido: FAIL, bin/forge-check:13352
- S2 · `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` · espera: OK · obtido: FAIL, tests/test_git_neutro.py:287

## Parecer
Reprovado por dois testes da suíte que falham sempre neste commit, os dois por linha nova do PR. O desenho está certo e os consertos são de uma linha cada.

- A1: o valor já sai de `caminho_impresso`, então não há saída crua de fato; o que falha é a guarda, que decide pelo nome da variável. Passar pelo sanitizador na interpolação atende à guarda sem mexer nela.
- A2: é a chamada que descobre a versão do git para a condição de pulo.

O que foi conferido:
- Conferência de cópia limpa: o conteúdo de submódulo que deixou de ser lido vira recusa na cópia já criada, na worktree da entrega e no `forge-patch`; a troca de commit do submódulo segue à vista; índice ilegível recusa. No `docs`, vira aviso, e documento dentro de submódulo já não entrava no delta.
- Uso comum, por sonda: repositório sem submódulo, worktree e clone com a pasta do submódulo vazia passam como antes; `fetch` e `diff` entre commits seguem lendo. O git 2.53 daqui aceita as opções novas.
- Teste que pode ser pulado (`test_isca_viva_na_config_roda_no_git_cru_e_nao_no_do_forge`): condição justa, só pela versão do git que tem o recurso; as opções montadas são conferidas em qualquer versão. No CI ele não foi pulado: o módulo rodou na parte 7/10, com git 2.56.1, verde e com 0 pulados. O log não traz a linha `ok` por teste que o corpo do PR manda procurar; a prova é a contagem de pulados.
- Testes locais: `tests.test_git_neutro`, 41 casos, 1 pulado (git 2.53); `tests.test_forge_patch`, 33 casos, verdes.
- Mutação no CI: as quatro specs do diff verdes.
- Tamanho: dentro do teto do H1.

afrouxamento real: não. As conferências mudadas passam a recusar mais, e nenhuma regra, bloqueio ou asserção existente saiu. A catraca pede o rótulo por dois motivos, não um: `bin/forge-check` é arquivo protegido, e a contagem de pulos em `tests/` subiu de 41 para 43.

CI do commit revisado: partes 3/10 e 6/10 da suíte vermelhas; por isso não há linha de CI verde.
