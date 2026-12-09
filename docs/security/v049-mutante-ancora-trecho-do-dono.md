---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-ancora-trecho-do-dono
commit: 5cba56a2a74cfab74dae4848fdcb410e0a96f378
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PR 1356, E1.1137)

Gatilhos: controle do Forge (o `forge-mutante --conferir --trecho` lê e aplica um patch fornecido por terceiro, o autor do trecho proposto ao dono).

- ci: 5cba56a2a74cfab74dae4848fdcb410e0a96f378 verde

## Achados
- A1 (bloqueante) bin/forge-mutante:1019 · aplicar_trecho cria a pasta e grava copia/<arquivo> antes de validar o caminho: caminho absoluto no patch sobrescreve o alvo absoluto com o arquivo de mesmo nome relativo da árvore (S1); `..` cria pastas fora da cópia (S2). Reproduzido.
- A2 (bloqueante) bin/forge-mutante:1016 · o nome vem de split("\t")[-1] do --numstat -z: arquivo novo `x<TAB>/caminho/abs` passa no git apply --check e no apply, e a gravação vai ao /caminho/abs, com rc 0 (S3). Por isso validar só com git apply --check não basta.

## Sondas
- S1 · árvore com tmp/.../alvo/vitima.sh = PAYLOAD; patch a//<scratch>/alvo/vitima.sh; forge-mutante --conferir --base HEAD~1 --trecho abs.patch (sem --rev) · espera: rc 2 e o alvo absoluto intacto · obtido: rc 2 e o alvo absoluto sobrescrito com PAYLOAD
- S2 · patch a/../fora/novo/z.py; forge-mutante --conferir --base HEAD~1 --trecho dotdot.patch · espera: rc 2 sem nada fora da cópia · obtido: rc 2 e a pasta $TMPDIR/fora/novo criada fora da cópia
- S3 · patch new file "b/x\t<scratch>/alvo/v3.sh" (C-quoted); git apply --check num repo vazio rc 0; forge-mutante --conferir --base HEAD~1 --trecho tabnovo.patch · espera: nada gravado fora da cópia · obtido: rc 0 e v3.sh absoluto sobrescrito com PAYLOAD3

## Detalhe dos achados
**A1.** Evidência: `bin/forge-mutante:1016-1020` (laço do `--numstat`): `(copia / arquivo).parent.mkdir(...)` roda antes de `ler(lido, arquivo)` e do `write_bytes`; com `arquivo` absoluto, `copia / arquivo` é o próprio caminho absoluto. Sem `--rev` (árvore), `ler(None, "/a/b")` passa no `alvo_seguro(Path.cwd(), ...)` porque o `split("/")` descarta o `/` inicial e lê `<repo>/a/b`; o `git apply` (segunda passada) recusa o caminho, mas a gravação já aconteceu. Com `--rev`, o `git show sha:/a/b` falha e sobra só o `mkdir` fora da cópia. Caminho de ataque: quem escreve o trecho (`docs/engineering/*.patch`, um agente ou contribuidor, inclusive por injeção de prompt) põe na branch o arquivo `home/<usuário>/.bashrc` (ou `~/.gitconfig`, hook de outro repositório, configuração do assistente) e o patch com o caminho absoluto; o dono ou o revisor roda o `--conferir --trecho` para conferir o trecho, possivelmente fora do sandbox, e o alvo é sobrescrito com conteúdo do atacante: execução de código na máquina de quem confere. Severidade: alta (local, mas é exatamente o uso previsto: conferir patch de terceiro). Esforço P. Dono: o autor do PR.

**A2.** Evidência: `bin/forge-mutante:1016`. O `--numstat -z` emite `adicionadas\tremovidas\tcaminho\0` sem aspas; nome com tabulação é partido e o código pega o último pedaço. Um patch que cria `x<TAB>/caminho/absoluto` é válido para o git (caminho relativo), passa no `--check` e no `apply`, e o código grava o arquivo relativo da árvore no caminho absoluto; a saída é rc 0, então nem o rc 2 avisa. Mesmo caminho de ataque e severidade do A1.

**Correção mínima esperada (A1 e A2 juntos):**
1. Ler o `--numstat -z` pelo formato: o caminho é o terceiro campo (`c.split("\t", 2)[2]`); campo vazio (renomeação com `-z`) seguido dos dois nomes em campos próprios.
2. Antes de qualquer `mkdir` ou gravação, recusar com `ValueError` (rc 2) o nome que seja absoluto, tenha componente `..`, `.` ou vazio, ou caractere de controle (tabulação, quebra de linha), e conferir que `(copia / arquivo).resolve()` fica dentro de `copia.resolve()`.
3. Testes de abuso em `ConferirTrechoDoDono`: S1 (absoluto), S2 (`..`), S3 (tabulação em arquivo novo), cada um com rc 2 e nada criado ou alterado fora da cópia; e o mutante que tira a validação morre.
`git apply --check` antes do laço não substitui os itens 1 e 2 (S3 passa nele).

**Conferido sem achado:** a pasta temporária é `TemporaryDirectory` e some mesmo com exceção; o `rmtree` não segue o link que o `git apply` cria na cópia; link e apagado viram `None` e contam como ausentes (`alvo_seguro`, linha 1023); a árvore de trabalho não muda pelo `git apply` (cwd na cópia; sonda com `GIT_DIR`/`GIT_WORK_TREE` exportados: `a.py` intacto); `--trecho` ausente ou ilegível cai no `except (RuntimeError, ValueError, OSError)` e sai rc 2, e nenhum caminho de erro vira rc 0 fora do A2; não há consumidor automático do `--trecho` (só uso manual), então rc 2 não é lido como aprovação em lugar nenhum; não afrouxa regra nem invariante.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do código (`5cba56a2`) verde; o vermelho do head `551c7812` é só a bateria de pareceres (review reprovado). Sondas em pasta descartável do revisor (scratchpad `security-engineer-244/p1`); a pasta criada pela S2 em `$TMPDIR/fora` foi removida. Ferramenta de varredura de segredos não usada (o delta não toca credencial).
