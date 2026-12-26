---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-init-instalar-pelo-lockfile
commit: cd66c31d3976cb19425281c22337f0dabe0089cf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: comando de instalar pelo lockfile no forge-init (PR 1785, E900.293)

## Achados
- A1 (recomendado) bin/forge-init:73 · O critério de "tem lockfile" é outro que o de `achar_lockfile` do `forge-copia`: lá valem também as subpastas diretas e só o caminho real. A ordem de `detecta` é a mesma. Registrar a diferença na ADR 0001 (linha do `instalar.json`), que só cita o `forge-copia`.

## Parecer
Aprovado. Afrouxamento real: não.

- **Lugar e leitura:** a escolha fica no ponto que já montava o comando, lê só o `instalar.json` do Forge e usa as chaves `detecta` e `por_lockfile`, que já existiam. Não há mecanismo novo nem lista de lockfile repetida no script. São 10 linhas mexidas, um comportamento só.
- **Sem lockfile, ou stack sem `por_lockfile`:** segue igual à develop, com `comandos`. Provado pelos testes com a `node-react` sem arquivo e com a `python` em três casos; `instalar.json` sem `detecta` também mantém o comando.
- **Critério (raiz, primeiro de `detecta`):** a ordem combina com o `forge-copia --instalar`: `pnpm-lock.yaml` antes de `package-lock.json`, e a raiz antes de tudo. A diferença está no A1 e só afeta o texto da dica: projeto com lockfile apenas em subpasta recebe o mesmo comando de hoje.
- **Por que não afrouxa:** o valor é a dica mostrada quando falta ferramenta; nenhuma condição de bloqueio muda. O texto vem sempre do Forge, e a recusa de aspa simples e o `python3 -I` ficam.
- **Testes:** seis casos novos cobrem o comportamento e as bordas, com o `forge-init` rodando de fora do destino. Os seis mutantes declarados, que o autor não tinha rodado, passaram na mutação do CI.
- **Merge da base:** o diff contra a develop `a26993d0d` tem só os quatro arquivos do item.

Rodado aqui: a classe `ForgeInitEscolheOComandoPeloLockfile` (6 testes, OK) e `shellcheck bin/forge-init` (sem achados). O módulo inteiro com `LeituraEstatica` não terminou em 170 s nesta máquina; vale a suíte do CI, verde nas dez partes.

- ci: cd66c31d3976cb19425281c22337f0dabe0089cf verde
