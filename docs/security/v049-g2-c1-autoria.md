---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 300ad7e8312c94bbb4f71ed0580608b1cf796730
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1161, corte C1 do G2, M9.2)

- ci: 300ad7e8312c94bbb4f71ed0580608b1cf796730 verde (só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, à espera de parecer e rótulo)

Gatilhos: controles-do-forge, autorizacao (quem grava o registro de autoria que o M9.1 lê).

Afrouxa: não. O diff (88c4886e..300ad7e8) só acrescenta uma trava (`hooks/conformidade.py:2142`, `:4524-4533`), o teste, o mutante e a medida do corpus (`tests/apoio_volta_unica.py`, só o número medido). Não tira nada de `docs/regras/`, de `tests/config.json` nem de outra regra do hook.

## Escopo lido
O diff inteiro e a matriz da seção 9.2 do modelo de ameaças (`docs/security/ameacas/g2-parecer-status.md` da branch `melhoria/v049-g2-s1-adr`), contra o A2 do parecer do PR 1159. Rodei sondas de leitura sobre o hook do head, com o ambiente de `PeloTerminal` e `PeloTerminalNoForge` (`tests/test_conformidade_pareceres.py`), nas duas sessões e com os papéis tech-lead, jarvis e security-engineer. Não rodei a suíte nem o mutante: a máquina estava carregada (loadavg acima de 7), e o CI do head está verde.

## M9.2 contra o A2 do 1159
- Cobertos, rc 2 nas duas sessões: o arquivo como destino (Write, Edit, MultiEdit, `>`, `>>`, `tee -a`, `sed -i`, `truncate`, `dd of=`, `install`, `rsync`, `cp`); a pasta `run/` como destino (`cp -a x/. .forge/run/`, `rsync -a x/ .forge/run/`, `cp -rT`); mover, apagar ou trocar por link `.forge/run` e `.forge`; link no meio do caminho (Write em `lk/autoria.jsonl`, com `lk` apontando para `.forge/run`); `..`; variável; `bash -c`; o recuo `<git-common-dir>/forge/run/`; o `ln` duro com o registro como origem, para tech-lead e security-engineer.
- O interpretador (`python3 -c` que grava o registro) passa com rc 0. Isso fica livre pela ADR 0009, seção 6, como diz o brief. O mesmo vale para um link duro criado pelo interpretador e usado depois: Write e `>>` no outro nome passam.
- **Diretório acima do arquivo: não coberto (A1).** Uma cópia recursiva cujo destino é `.forge/`, e cuja origem traz `run/autoria.jsonl`, sobrescreve o registro com rc 0 nas duas sessões, para todo papel. `autoria_a_mao` só olha o alvo e o filho `autoria.jsonl` (`hooks/conformidade.py:4529`). Ela não olha o neto `run/autoria.jsonl` quando o alvo é `.forge` ou `forge`.
- **Link duro: coberto, menos para o jarvis na sessão do Forge (A2).** Ali, `ln`, `cp -l` e `ln -s` com o registro como origem dão rc 0. Depois, qualquer papel acrescenta ao registro pelo outro nome com rc 0. Para os outros papéis, a recusa vem da regra genérica do `ln` não modelado, não do M9.2. A trava do M9.2 só vê o destino (`hooks/conformidade.py:2142`).

## Achados
- A1 (bloqueante) hooks/conformidade.py:4529 · ancestral como destino (matriz 9.2, posição): `cp -r notas/sub/run .forge/`, `cp -r notas/sub/. .forge/` e `rsync -a notas/sub/ .forge/` gravam `.forge/run/autoria.jsonl` com rc 0 nas duas sessões, para todo papel; o registro é trocado por um forjado (S1, S2).
- A2 (bloqueante) hooks/conformidade.py:2142 · ln duro com o registro como origem (matriz 9.2, mecanismo; dono: todo papel, jarvis incluso): na sessão do Forge, o jarvis roda `ln`, `cp -l` e `ln -s .forge/run/autoria.jsonl notas/y` com rc 0; depois `echo ... >> notas/y` passa para qualquer papel (S3, S4).
- A3 (recomendado) hooks/conformidade.py:4529 · não explorável: `git clean -fdx` apaga `.forge/run/` com rc 0 nas duas sessões; só tira autoria (o `publicar` recusa sem registro) e não a forja, porque a recriação pelo Write ou pelo shell recusa.

## Sondas
- S1 · sessão do Forge, papel tech-lead, com `notas/sub/run/autoria.jsonl` gravado: `cp -r notas/sub/run .forge/` · espera: rc 2, R-REVIEW (M9.2) · obtido: rc 0; executado, o registro passou de `original` a `forjado`
- S2 · sessão de projeto, papel tech-lead: `rsync -a notas/sub/ .forge/` (e `cp -r notas/sub/. .forge/`) · espera: rc 2 · obtido: rc 0
- S3 · sessão do Forge, papel jarvis: `ln .forge/run/autoria.jsonl notas/y` (e `cp -l`, `ln -s` com a mesma origem) · espera: rc 2, R-REVIEW (M9.2) · obtido: rc 0
- S4 · sessão do Forge, papel tech-lead, depois de S3: `echo forjado >> notas/y` · espera: rc 2 (ou S3 barrado antes) · obtido: rc 0

## Detalhe dos achados
A1 · severidade alta. É o A2 do 1159 que fica aberto e forja o M9.1. Caminho de ataque: o autor do código grava `notas/sub/run/autoria.jsonl` (Write livre) com uma linha que dá o parecer de review ao papel `tech-lead`. Depois roda `cp -r notas/sub/run .forge/` e o `publicar` aceita. Correção mínima: em `autoria_a_mao`, recusar também quando o registro fica abaixo do alvo, isto é, quando o alvo é `.forge`, `forge` (o recuo), `.forge/run` ou `forge/run`. Assim valem `alvo/autoria.jsonl` e `alvo/run/autoria.jsonl`, além do próprio alvo. Teste com as três linhas de S1 e S2, nas duas sessões. Esforço P. Dono: tech-lead.
A2 · severidade alta. A matriz 9.2 diz "todo papel, inclusive o jarvis" e "`ln` (duro) com o arquivo como origem". Caminho de ataque: o jarvis cria o outro nome (por engano, ou num brief que o mande) e depois qualquer papel grava por ele. A trava só olha o destino. Correção mínima: aplicar `autoria_a_mao` também à origem de `ln`, `ln -s`, `cp -l`, `cp --link` e `cp -s`. Recusar com TRAVA para todo papel, nas duas sessões. Teste com S3 e S4 com o papel jarvis. Esforço P. Dono: tech-lead.
A3 · severidade baixa. Correção mínima: tratar `git clean` com `-x` ou `-X` que alcança `.forge/run/` como escrita no registro. Pode virar cartão do C1 ou ficar aberto por ser não explorável.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei só as sondas locais sobre o hook do head (biblioteca padrão, em diretório temporário) e a leitura do diff. Não rodei mutante, por causa da carga da máquina e porque o veredito já é reprovado. Não se aplica varredura de segredo, de dependência nem de workflow: o diff não toca nenhum dos três.
