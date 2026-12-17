---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-extra-marketplaces
commit: cf17fe76029709cf25e4d4d5fc1346dc0dd9472c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2548), PR 1562, forge atualizar com extraKnownMarketplaces.forge de outra fonte

Escopo do brief: não edita o settings do usuário nem a configuração gerenciada, a mensagem não sugere fonte não confiável, a leitura do settings não executa nada. Diff lido: `origin/develop...cf17fe76` (bin/forge-atualizar, tests/test_atualizar.py, tests/test_forge_atualizar_extra_marketplaces.py, o fragmento do changelog, a spec de mutantes). O head do PR (3cefcdbd) só soma o parecer de review sobre o Revisar-sha.

## Gatilhos
Gatilhos: leitura de configuração do usuário e da gerenciada (arquivos fora do repositório), texto que orienta troca de fonte de código executável (marketplace de plugin).

## Conclusão por ponto
- **Não edita o settings:** `bin/forge-atualizar:116-137` só faz `read_text` e `json.loads`; nenhum caminho de escrita, e `bin/forge-atualizar:382-385` sai com 1 antes da develop, do plugin e do ponto de retorno. Sonda local (módulo carregado num HOME e numa pasta gerenciada temporários, as duas declarando outra fonte): sha256 e mtime dos dois arquivos iguais antes e depois de `marketplace_declarada` e `explicar_declarada`. Os testes `assert_parou_antes_de_mexer` provam que não há `marketplace add`, a develop não anda e não há ponto de retorno.
- **A leitura não executa nada:** só leitura de JSON (sem eval, sem subprocesso, sem expansão de caminho vinda do arquivo); `glob` só sobre as pastas fixas de `GERENCIADOS` (`bin/forge-atualizar:112`). A sonda pôs uma entrada `hooks` com comando no settings: não rodou. Erro de leitura ou JSON quebrado é ignorado (`bin/forge-atualizar:133`), coberto por `test_sem_entrada_ou_com_a_fonte_exata_nada_e_achado`.
- **A mensagem não sugere fonte não confiável:** o caminho 1 usa a fonte que o usuário ou o administrador já declarou (a mesma que o Claude Code já usa); o caminho 2 propõe `alvo` (`bin/forge-atualizar:128`), montado de `fv.url_do_forge()`, que passa por `url_valida` (só https, sem credencial, sem espaço, sem `-` inicial) e vem do `repository` do plugin ou de `FORGE_REPO_URL` do próprio usuário. Na gerenciada, manda pedir a quem administra, sem sugerir contornar (`bin/forge-atualizar:141,150`).

CI do head 3cefcdbd (árvore de código igual à do Revisar-sha): suíte 1/10 a 10/10, instalação, mutação das specs do diff, catraca e verificações longas verdes; pendente só `bateria (espera parecer)`. Teste novo rodado localmente: 8 testes, OK.

## Achados
- A1 (recomendado) bin/forge-atualizar:136 · não explorável: a fonte declarada vai ao terminal sem filtrar caractere de controle (sonda: ESC passou); só quem escreve o settings ou a gerenciada a controla, e esse já executa código por hook. Endurecer: recusar caractere de controle em fonte_para_add.

## Sondas

## Detalhe dos achados
A1 · evidência: `bin/forge-atualizar:136` mostra `fv.fonte_para_add(fonte)`, e `fonte_para_add` (`bin/forge_versoes.py:325`) só recusa espaço e `-` inicial; ESC numa `url` chegou ao texto. Caminho de ataque: nenhum realista, pois escrever `~/.claude/settings.json` ou `/etc/claude-code` já dá execução de código por outros meios. Severidade: informativa. Correção mínima: trocar `\s` por `[\s\x00-\x1f\x7f]` na checagem de `fonte_para_add` e, no recuo para `json.dumps`, já sai escapado. Esforço: P. Dono: o autor da etapa (Forge).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura do diff, a suíte nova e uma sonda local em pasta temporária; sem varredura externa.
