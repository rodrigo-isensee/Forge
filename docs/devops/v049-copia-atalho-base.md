---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 82f495fb9379741012af9253a521e06ddad3e24d
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-16
---
# Review de devops: v049-copia-atalho-base (PR 1556, E1.2484)

## Achados
- A1 (recomendado) scripts/jarvis:81 · o `timeout 120` manda TERM só ao python da forge-copia; um git filho pode sobreviver ao corte. Use `timeout -k 5 120`; o teto próprio da forge-copia (600 s) limita o resto.
- A2 (recomendado) scripts/jarvis:66 · a medição do fsck com carga abaixo de 3,0 segue aberta (carga 8,3 agora); registre-a como condição do PR da homolog.

## Detalhes
Aprovado, sem bloqueante. Mudança em `scripts/jarvis`, `README.md`, `bin/forge-testes` (mapa) e testes; nenhum arquivo de `.github/`, container ou IaC.

- Tempo da abertura: `teto_base=120` com `timeout` por fora de `python3 -I bin/forge-copia base --atualizar`; rc 124 vira aviso com os segundos e a sessão abre; outro rc também só avisa (última linha do registro). Nunca bloqueia a abertura. A estimativa do desenho é de 20 a 60 s na criação e só `fetch` depois.
- Uma vez por abertura: roda só quando não há sessão tmux aberta, e a reentrada no tmux leva `FORGE_ABERTURA_FEITA=1`, então reanexar não repete.
- Log: `${XDG_STATE_HOME:-~/.local/state}/forge/base-na-abertura-<projeto>.log`, nome saneado, sobrescrito a cada abertura (não cresce); a linha da tela traz os segundos e o caminho.
- `FORGE_BASE=0` desliga; valor fora de 0 ou 1 recusa com rc 2 antes de qualquer ação.
- Guardas: não roda no Forge (cabe ao jarvis-forge), nem sem `.forge/config.json`, nem fora da raiz do git; forge-copia sem `--atualizar` avisa e segue; a chamada é do plugin, não do work tree.
- Custo e segurança: sem CI novo, sem serviço pago (`R-CUSTO`); sem segredo no log (a saída da forge-copia é gravada, não eco de credencial; o ajudante de credencial é a E1.2460/O1, fora deste PR).
- Verificado: `tests/test_jarvis_base_abertura.py` 15 testes OK na cópia; `shellcheck scripts/jarvis` limpo; CI do PR no head 357ddab3: suíte 1 a 10, bateria 3.14, mutação, catraca e instalação verdes. `actionlint` e `zizmor` não se aplicam (sem workflow).
- Medição do fsck (`git fsck --full --no-dangling` numa base nua do projeto node-react e o `--atualizar` inteiro): não feita, pois a carga é 8,33 (limite 3,0). Fica para antes do PR da homolog, como o desenho manda; regra do número: até 90 s o teto de 120 s fica.

## Custo e rollback
Sem minutos de CI novos além da suíte do PR; sem recurso novo. Rollback: reverter o commit, ou `FORGE_BASE=0` por usuário sem tocar no código.

## Revalidação no head b9962b06 (E1.2515)
Aprovado, sem bloqueante. Delta lido de 357ddab3 a b9962b06 em `scripts/jarvis` (e `bin/forge-copia:605`, que sustenta a frase de segredo).

- umask: `( umask 077 && mkdir -p ... && timeout ... > "$registro" )` em subshell; o umask não vaza para o resto da abertura, a pasta e o registro nascem só do dono, e o `|| rc=$?` segue valendo (rc do subshell). Correto.
- Guarda `-x`: `[ ! -x "$ferramenta" ]` troca o `grep` por `--atualizar`; ferramenta ausente ou sem permissão avisa e segue, sem bloquear a abertura. Se o `--atualizar` sumir de uma forge-copia executável, o python recusa com rc e o ramo de erro mostra a última linha. Aceitável.
- Registro vazio: `${ultima:-sem saída, ...}` cobre o registro não escrito; a saída do `tail` fica em variável.
- Frase "sem segredo no log" do parecer anterior: o caminho do `base --atualizar` só imprime a URL depois de `URL_DA_BASE.fullmatch` (forge-copia:1150, 1155, 1168), que não admite `usuario:senha@`; a recusa de origin fora da lista agora passa por `sem_credencial()` (forge-copia:605 e 1080), que mascara `://***@`. A frase vale para o `base --atualizar`. A ressalva do ajudante de credencial (E1.2460/O1) segue fora deste PR.
- Verificado: `shellcheck scripts/jarvis` limpo, `bash -n` ok, `tests/test_jarvis_base_abertura.py` 18 testes OK na cópia. ci no head b9962b06 lido na hora (`gh pr view 1556`, `gh run list`): verde (suíte 1 a 10, bateria 3.14, mutação das duas specs, catraca, instalação, teto de pulados; os SKIPPED são os jobs de push na develop). O run do 357ddab3 foi cancelado e rerodado verde; neste head não houve rerun. `actionlint` e `zizmor` não se aplicam (sem workflow).

### Achados da revalidação
- A3 (recomendado) bin/forge-copia:1113 · `base_conferida` ainda imprime a URL na recusa de origin fora da lista, sem `sem_credencial()`; é o caminho do `clone`, fora do log do atalho. Aplique o mesmo mascaramento em outra entrega.
- A1 e A2 do parecer anterior seguem abertos como recomendado (`timeout -k 5 120`; fsck com carga abaixo de 3,0 antes do PR da homolog).

## Revalidação no head 82f495fb (E1.2532)
Aprovado, sem bloqueante. Delta lido de b9962b06 a 82f495fb em `scripts/jarvis:89` (e o teste novo).

- Ramo de erro: `[ -e "$registro" ] || ultima="sem saída, o registro ... não foi escrito"` distingue registro inexistente de registro vazio; o `${ultima:-...}` cobre o vazio com mensagem própria. Só muda o texto do aviso; o rc e o fluxo (a sessão abre assim mesmo) ficam como estavam.
- Pipeline, container, IaC e ambiente: nada tocado (`.github/`, `Dockerfile*`, `compose*` sem mudança no delta). Sem custo novo (`R-CUSTO`).
- Verificado: `shellcheck scripts/jarvis` limpo, `bash -n` ok, `tests/test_jarvis_base_abertura.py` 19 testes OK na cópia. Os commits após 82f495fb (82d4fa83 e a81a1ce8) são só pareceres em `docs/`. CI no head a81a1ce8 lido na hora: 3 sucessos, 5 pulados (jobs de push), 7 ainda em andamento; o merge é do `tech-lead` com tudo verde. Sem rerun meu. `actionlint` e `zizmor` não se aplicam (sem workflow).
- A1, A2 e A3 seguem `recomendado` e abertos; nenhum promovido.
