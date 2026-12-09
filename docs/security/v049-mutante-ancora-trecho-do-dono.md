---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-ancora-trecho-do-dono
commit: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PR 1356, E1.1143, volta 1)

Gatilhos: controle do Forge (o `forge-mutante --conferir --trecho` lê e aplica um patch fornecido por terceiro).

- ci: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79 verde

Delta lido (`forge-check parecer delta`, 5cba56a2..4d56eeaf): no domínio só `bin/forge-mutante` (`nomes_do_numstat` :1005, `caminho_na_copia` :1010-1017, chamada em :1032 antes do `mkdir` e do `write_bytes`). Testes, mutantes e changelog ficam fora do domínio; rodei só os três testes de abuso novos.

## Achados anteriores
- A1 (bloqueante): resolvido. `caminho_na_copia` (bin/forge-mutante:1010-1017) recusa com ValueError, antes de qualquer `mkdir` ou gravação, caractere de controle, parte vazia (o absoluto), `.`, `..` e `resolve()` fora da cópia. S1 e S2 refeitas: rc 2 e nada criado nem alterado fora da cópia.
- A2 (bloqueante): resolvido. `nomes_do_numstat` (:1005) pega o terceiro campo inteiro (`split("\t", 2)[2]`); o nome com TAB chega inteiro e cai no filtro de controle. S3 refeita (arquivo novo e editado): rc 2, alvo intacto.

## Sondas
- S1 · patch a//<scratch>/alvo/vitima.sh, árvore com o mesmo caminho relativo = PAYLOAD; `forge-mutante --conferir --base HEAD~1 --trecho s1.patch` · espera: rc 2, alvo intacto · obtido: rc 2 (caminho inválido), alvo ORIGINAL
- S2 · patch a/../fora/novo/z.py (e a/../../fora2/sub/x.py, do review) · espera: rc 2 sem pasta fora · obtido: rc 2, nenhuma pasta fora* criada
- S3 · new file "b/x\t<scratch>/alvo/v3.sh" (e a variante de edição v2.sh) · espera: rc 2, alvo intacto · obtido: rc 2 (caractere de controle), alvos ORIGINAL
- S4 · new file "b/x\n<scratch>/alvo/v4.sh" (quebra de linha) · espera: rc 2 · obtido: rc 2 (caractere de controle), alvo intacto
- S5 · patch que cria o link `l` -> <scratch>/alvo e o arquivo `l/vitima.sh` · espera: nada escrito pelo link · obtido: rc 2, o `git apply` recusa "beyond a symbolic link"; o laço só grava arquivo comum, então não há link na cópia antes da validação
- S6 · commit forjado (git mktree) com `.git/config` (core.worktree e core.fsmonitor para fora) e patch que toca `.git/config` · espera: nada executado nem escrito fora · obtido: rc 2 (`git apply`: invalid path '.git/config'), nada fora
- S7 · renomeação a.py -> b.py; nome não UTF-8 (byte 0xff) · espera: rc 2 · obtido: rc 2 nos dois (o `decode` estrito levanta ValueError)

## Conferido sem achado
Corrida entre validar e gravar: a cópia é `TemporaryDirectory` (0700, do próprio usuário) e só ganha arquivo comum no laço; quem trocaria um componente por link já tem a escrita que ganharia. O `.git/config` da S6 chega a ser gravado dentro da cópia na primeira passada, mas exige commit com `.git` na árvore (o fsck do remoto o recusa) e o `git apply` sem `--index` com essa config não roda o fsmonitor nem segue o core.worktree (sonda direta, rc 0, nada fora): sem caminho de ataque. Mutante local que esvazia `caminho_na_copia` derruba os três testes de abuso novos de `ConferirTrechoDoDono`. Não afrouxa regra nem invariante.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `4d56eeaf` verde (só o check de espera do parecer pendente). Sondas em pasta descartável do revisor (scratchpad `security-engineer-245`). Varredura de segredos não usada (o delta não toca credencial).
