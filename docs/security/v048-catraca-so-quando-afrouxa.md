---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1101, catraca pede o rótulo só quando afrouxa, 1ª rodada, E14.1069)

Revisor: security-engineer, não o autor. Diff lido por inteiro contra a `develop` (`90c0f0e9..3b2086bf`, 7 arquivos): `tests/catraca.py`, `tests/test_catraca_so_quando_afrouxa.py`, quatro specs em `tests/mutantes/` e o fragmento do changelog. Conferido contra o meu parecer de desenho (CATRACA-ROTULO-SO-AFROUXA, E14.1049): ataques 1 a 3 e testes A1 a A12.

- ci: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4 verde
- Teste novo de abuso rodado localmente no head: `tests/test_catraca_so_quando_afrouxa.py`, 24 testes, OK.

Gatilhos: controle do Forge (`tests/catraca.py`, núcleo de PROTEGIDOS), regra de bloqueio da catraca, leitura de status e comentário pela API no CI.

## O que está certo (conferido no código e no teste)
- Parecer forjado ou velho (ataque 1; A1 a A5): o arquivo do head não vale; vale só o status `parecer-seguranca` mais novo da conta aceita no head do PR, com o comentário íntegro (sha256), `aprovado`, `commit:` igual ao head e uma única linha `afrouxa:` com `não` (`tests/catraca.py:1414-1427`, pelo `conferir` da base em `bin/forge_pareceres.py:185-205`). No CI o registro M4.1 é o do próprio status, como o desenho aceitou.
- Fuga do caminho dispensado (ataque 3; A6, A7): apagar, renomear, symlink e modo caem em `mesmo_arquivo_e_modo` e no blob igual ao do head do PR (`tests/catraca.py:1395-1401`); `ramo` vazio sai antes (`:1433`); qualquer exceção devolve as violações como vieram (`:1439-1441`); o `HEAD_SHA` vazio ou fora de `{head, head^2}` não dispensa.
- Corpus (A8): fixture de bloqueio da base preservada pelo conteúdo e nenhuma fixture nova ou mudada com `codigo` 0 (`:1404-1410`), mais estrito que o C7 do desenho.
- Núcleo e lista (A10, A11): só sai `msg_protegido` de `DIA_A_DIA`; a lista é fechada, fora de `MONOTONICAS`, e o CI roda a catraca e o `forge_pareceres` da base (`.github/workflows/catraca.yml:50-55`, `tests/catraca.py:1360-1366`).

## Achados
- A1 (bloqueante) tests/catraca.py:1355 · a cerca A9 só vê import e exec/eval por nome: a guarda movida para `tests/` ou `docs/` e lida por `open`, rodada por `subprocess` ou por `getattr(...,'ex'+'ec')` passa com o parecer; o 2.º PR afrouxa esse arquivo sem rótulo (S1-S3).

## Sondas
- S1 · harness de tests/test_catraca_so_quando_afrouxa.py, base com `import subprocess`; head: tests/guarda.py novo e decide() `return subprocess.run(['python3','tests/guarda.py',p]).returncode`; publica() · espera: mudança em hooks/conformidade.py em sem_os_dispensados · obtido: [] (dispensada)
- S2 · harness de tests/test_catraca_so_quando_afrouxa.py; head: docs/isencoes.txt novo e decide() `if p.startswith('/etc') and p not in open('docs/isencoes.txt').read():`; publica() · espera: mudança em hooks/conformidade.py em sem_os_dispensados · obtido: [] (dispensada)
- S3 · harness de tests/test_catraca_so_quando_afrouxa.py; head: tests/guarda.py novo e `getattr(globals()['__builtins__'], 'ex' + 'ec')(open('tests/guarda.py').read(), g)` no hook; publica() · espera: mudança em hooks/conformidade.py em sem_os_dispensados · obtido: [] (dispensada)

## Detalhe dos achados
**A1 (bloqueante, severidade média).** Evidência: `tests/catraca.py:1355-1356` (`DINAMICOS`), `:1369-1377` (`_usos`), `:1402` (a comparação), `:1354` e `:1399` (`ACOMPANHANTES` = `tests/`, `docs/`, `changelog.d/` mudam junto sem tirar a dispensa). O desenho (ataque 2) pede a guarda movida para um módulo fora de PROTEGIDOS que o arquivo `DIA_A_DIA` "importa ou lê"; o docstring e o changelog prometem "nenhum import ou carga de código novos". Só o import e os nomes de carga direta são vistos.
Caminho de ataque: o autor (agente) troca a decisão de `hooks/conformidade.py` por uma leitura de `docs/<x>` ou uma execução de `tests/<x>.py` (o hook já importa `subprocess` e usa `open`), sem fixture nova que libera; a segurança publica `afrouxa: não` porque, nesse commit, o comportamento é o mesmo. A partir daí o efeito real vive num arquivo fora de PROTEGIDOS, e um 2.º PR afrouxa a guarda mudando só `docs/<x>` ou `tests/<x>.py`, sem rótulo e sem parecer. A cerca mecânica existe para que a dispensa não dependa só da leitura do revisor; ela não cobre esse caso (S1 a S3).
Correção mínima: em `DINAMICOS`, contar também os nomes que leem arquivo, criam processo ou acessam por reflexão; a lista inteira a acrescentar: `open`, `read_text`, `read_bytes`, `read`, `loads`, `load`, `Popen`, `run`, `call`, `check_call`, `check_output`, `getoutput`, `getstatusoutput`, `system`, `popen`, `execv`, `execve`, `execl`, `execle`, `execlp`, `execlpe`, `execvp`, `execvpe`, `spawnv`, `spawnve`, `spawnl`, `spawnle`, `spawnlp`, `spawnvp`, `getattr`, `globals`, `vars`, `locals`, `__dict__`, `__getattribute__`. A contagem já é por ocorrência: um uso a mais no head que na base tira a dispensa (volta ao rótulo; falha fechada, só mais atrito). Alternativa equivalente: tirar a dispensa também quando o head traz constante de texto nova que começa por um prefixo de `ACOMPANHANTES`, junto com os nomes acima. Mais os testes S1, S2 e S3 em `tests/test_catraca_so_quando_afrouxa.py` (com a base já importando `subprocess`), terminando com o rótulo pedido, e o docstring de `dia_a_dia_sem_afrouxar` e o changelog dizendo o que a cerca cobre. Esforço P. Dono: autor do PR (developer da catraca).

Fora do achado, aceito pelo desenho: em `bin/forge_tamanho.py` (sem corpus) e em qualquer isenção nova escrita direto em `hooks/conformidade.py` sem fixture, o controle é só o parecer `afrouxa: não` da conta aceita; é a decisão do dono que trocou o rótulo pelo parecer nesses dois arquivos.

## Riscos aceitos e ferramentas
Sem riscos aceitos. Ferramentas: leitura do diff, a suíte nova rodada localmente e sondas sobre o harness do próprio teste (apagadas depois). `gitleaks`, `zizmor` e `actionlint` não se aplicam (nenhum workflow nem segredo no diff).
