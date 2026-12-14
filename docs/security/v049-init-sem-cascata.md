---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-init-sem-cascata
commit: c070656be9323957c29a78b2b606d6796c77327f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2112, PR 1478, init sem cascata)

1.ª rodada, diff inteiro de `f8fdb2ce..c070656b`: `bin/forge-init` (função `preencher`, troca dos 7 marcadores numa passada só, com o interpretador isolado por `-I` e sobre bytes), o teste `ForgeInit.test_valor_com_outro_marcador_entra_como_digitado`, `tests/mutantes/v049-init-sem-cascata.json` e a âncora realinhada em `tests/mutantes/v0479-k152-prepush-sem-deps.json`.

- ci: c070656be9323957c29a78b2b606d6796c77327f verde

Gatilhos: CI/CD e configuração (o init grava no projeto o modelo do workflow e o `.claude/settings.json`).

## Conclusão
Aprovado. Nenhum achado no diff. As três perguntas do brief:

1. **Injeção de comando e escrita fora do projeto:** não há. Os valores vão como argumentos (`bin/forge-init:76`), o programa vem de heredoc com delimitador entre aspas (sem expansão), nenhum valor passa por shell, `eval` ou expressão regular: o padrão (`bin/forge-init:81`) é montado só das 7 chaves fixas, com `re.escape`, e a troca é por função (`bin/forge-init:85`), então `\1`, `\g<0>` e `&` no valor saem literais. O caminho de escrita (`alvo`, `bin/forge-init:163`) vem da lista de arquivos do modelo, nunca de um valor. Valor que começa com `-` não vira opção: depois do `-` tudo é argumento do programa. Sonda local (abaixo) confirmou.
2. **`-I` e bytes:** o `-I` tira o diretório corrente e as variáveis de ambiente do interpretador do caminho de importação desta chamada; módulo plantado no diretório corrente não carrega no `preencher` (sonda). A leitura e a escrita em binário com `os.fsencode` preservam byte a byte o valor (inclusive byte fora de UTF-8 e nova linha) e o arquivo do modelo, sem depender da localidade. O caminho fica fechado nesta chamada; as outras chamadas do interpretador no mesmo arquivo continuam abertas (cartão C1 abaixo, anterior ao PR).
3. **Nada deixou de ser gravado:** o init da base e o do head, rodados com os mesmos argumentos para cada stack do Forge, deram árvores idênticas (`diff -r`, 43 arquivos cada) e os mesmos modos (`find -printf '%m %p'`). O `chmod +x` (`bin/forge-init:182`), o pulo do `pre-push.local` e a mescla do `.claude/settings.json` ficaram como estavam. Diferença de comportamento só com valor que antes quebrava a troca (barra invertida seguida de dígito, nova linha): antes o init abortava no meio; agora grava o valor como digitado.

Provas locais: `tests.test_forge.ForgeInit.test_valor_com_outro_marcador_entra_como_digitado` e `tests.test_prepush_k152.ForgeInitGravaOComandoDeInstalar` rodados na cópia: OK (4 testes). Os mutantes de `tests/mutantes/v049-init-sem-cascata.json` (volta à cascata; cópia crua do modelo) e a âncora do `{{INSTALAR}}` apontam para trechos que existem no head.

Sondas executadas (não provam bloqueante; registro da conferência): valores `--nome` com nova linha, `-c`, `$(touch …)` e crases, `--descricao` com `\g<0> \1 & | / ; ../../x`, bytes `\xff\xfe` e `{{PROJETO}}`, `--pronto '-I; …'` saem literais no `CLAUDE.md`, sem arquivo criado fora do destino e sem comando executado; o módulo de expressão regular plantado no diretório corrente não é importado pelo `preencher` isolado.

## Sondas

## Detalhe dos achados
Sem achado no diff. Dois cartões fora do diff (anteriores ao PR, a abrir pelo Jarvis; não bloqueiam este PR):

- **C1 (média) módulo plantado no diretório corrente executa no init.** Evidência: `bin/forge-init:94`, `:140`, `:185`, `:201`, `:221` e `:243` chamam o interpretador sem `-I` (o `-c` de `:36` também, embora só importe módulo embutido). Caminho: quem roda `forge-init` dentro de um repositório de terceiro (adoção de projeto existente, destino `.`) com um módulo de nome da biblioteca padrão (o de JSON ou o de expressão regular) na raiz executa o código dele com o usuário local. Sonda reproduzida na base e no head: com esses dois módulos plantados, o init os importou (arquivo-marca criado) nas chamadas sem `-I`. Correção mínima: `-I` em todas as sete chamadas listadas (`:36`, `:94`, `:140`, `:185`, `:201`, `:221`, `:243`), mais um caso de abuso com módulo plantado no destino. Esforço P. Dono: o autor do `bin/forge-init`.
- **C2 (baixa) escrita segue link simbólico do destino.** Evidência: `bin/forge-init:177` testa `-e` (falso para link pendente) e `:181`/`:182` abrem e dão `chmod` seguindo o link; com `--forcar`, segue também o link para arquivo existente. Caminho: repositório de terceiro com, por exemplo, `CLAUDE.md` apontando para um arquivo da casa do usuário faz o init escrever o modelo lá. O conteúdo é o do modelo (não do atacante), daí baixa. Igual à redireção da versão anterior. Correção mínima: pular (com aviso) o `alvo` que é link simbólico (`[ -L "$alvo" ]`), como já faz `bin/forge-init:216`. Esforço P. Dono: o autor do `bin/forge-init`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, execução local do init da base e do head em diretório temporário, testes unitários citados. Varredura de segredos e SAST não se aplicam ao diff (sem segredo, sem dependência nova).
