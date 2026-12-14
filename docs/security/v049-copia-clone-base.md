---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 96ef72ad89a9c23339992f8189293161f931123c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1488, C2 do COPIA-LEVE-DISCO), volta 2, E1.2211

Gatilhos: controle do Forge (forge-copia), integridade de objetos git entre agentes, sandbox (pasta de estado fora do allowWrite).

Delta lido (`forge-check parecer delta`): `6db05c5a..96ef72ad`. No domínio está só `bin/forge-copia:859-860` (`base_conferida`). Os testes novos de `tests/test_forge_copia_base.py` e `tests/mutantes/v049-copia-leve-7.json` também foram lidos. A rodada anterior fica no git.

## Resumo
O A3 está fechado. Dentro do sandbox (`SANDBOX_RUNTIME`), `base_conferida` recusa a base quando o processo pode escrever na pasta de estado, em `objetos/` ou na base (`os.access` W_OK, `bin/forge-copia:859`). A recusa vale para qualquer pasta corrente e para qualquer settings que tenha dado o allowWrite. Rodei de novo S3 e S4 com o `os.access` real: a pasta de estado temporária é gravável neste sandbox, como quando um allowWrite a cobre. As duas sondas saem sem `--reference` e com o conteúdo do remoto.

## Achados
- A4 (recomendado) bin/forge-copia:859 · não explorável: exige um allowWrite escrito à mão pelo usuário dentro de `objetos/<hash>.git` (o agente não grava o settings). O W_OK só olha a pasta de estado, `objetos/` e a base. Um bind gravável mais fundo (como `objects/`) passa, rodado de fora do repositório (S7)

## Sondas

## Detalhe dos achados
**A3 (anterior, bloqueante): fechado.** Evidência: `bin/forge-copia:859-860`. As provas estão em `/tmp/claude-0/s/319851714784/scratchpad/sondas3/sonda_c2v3.py` (herda a classe `Clone`, 23 testes OK; rodadas de novo nesta instância, mesmo resultado):
- S3: `os.chdir(home)` e clone com `--origem https` e `SANDBOX_RUNTIME=1`. `os.access` real dá W_OK verdadeiro. Obtido: rc 0, ref None, f.txt 'do remoto', aviso "se cruzam".
- S4: o mesmo S3, mas rodado de dentro da cópia do agente, que foi clonada antes e não tem o `settings.local.json`. Obtido: rc 0, ref None, f.txt 'do remoto', aviso "se cruzam".

Os testes que prendem a correção são `test_dentro_do_sandbox_a_base_que_ele_escreve_nao_vale_de_fora_do_repositorio_nem_de_outra_copia` (S3 e S4, com `os.access` simulado) e o controle `test_dentro_do_sandbox_a_base_que_ele_nao_escreve_vale`. Nesta estação, a pasta de estado real dá W_OK falso, por causa do bind somente leitura. Assim a base legítima continua valendo.

**A4 (recomendado, não explorável).** S7 sonda o mesmo caminho do S3, mas com o `os.access` simulado: falso para a pasta de estado, para `objetos/` e para a base, e real para `objects/`, que é gravável. Obtido: rc 0, `--reference-if-able` da base, f.txt 'falso'. Nesta estação, o sandbox faz isso de fato com um bind mais fundo: `os.access` dá falso em `/root` e na pasta de cache do gerenciador de pacotes, e verdadeiro na subpasta de logs dela. Para isso acontecer, o usuário teria de escrever à mão um allowWrite que aponta para dentro da pasta com nome de hash da base. O agente não grava o settings (denyWithinAllow), e de dentro do repositório o `cruza_o_sandbox` pega o caso nas duas direções. Severidade: baixa. Correção mínima, opcional: estender o W_OK a `objects/`, `objects/pack`, `objects/info` e às 256 pastas de objetos soltos, ou percorrer a base com `os.walk` (o custo é baixo). Esforço: P. Dono: o autor do PR (forge-copia).

**Outros caminhos procurados:**
- Fora do sandbox: S6 é o S3 sem `SANDBOX_RUNTIME`, e ainda clona da base envenenada. É o resíduo já registrado na volta 1, porque fora do sandbox só vale o cruzamento pelos settings. Os chamadores do `forge-copia clone` (o brief e o `forge-fechar`) rodam no agente, ou seja, dentro do sandbox.
- Corrida entre a conferência e o `git clone --reference-if-able`: o agente que o sandbox não deixa escrever na base não consegue trocá-la no meio. Quem pode escrever nela é o processo de outro projeto com allowWrite, e isso é o resíduo já registrado. Trocar a pasta de estado por um link exige escrever em `~/.local/state`, que é somente leitura. `objetos/` e a base são conferidos com `islink` depois do `realpath` de `estado()`.
- Variável de ambiente: o atacante é outro agente e não controla o ambiente de quem clona. Uma sessão sem sandbox já escreve direto nos executáveis, então está fora do modelo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Continuam os riscos residuais da volta 1: o allowWrite de outro projeto, os pacotes do alternates da cópia na sombra, e o processo fora do sandbox rodado de fora do repositório.
- ci: 96ef72ad89a9c23339992f8189293161f931123c verde
- detalhe: run 49400619071 concluído com success depois de rodar de novo a parte 6/10 (a falha anterior era de tempo em `tests.test_semaforo_rodada`, fora do diff). As 10 partes da suíte, as mutações (com a `v049-copia-leve-7.json`), a instalação, a bateria e a árvore estão verdes.

Ferramentas: leitura do diff, sondas locais sem rede sobre o arnês do teste e unittest dos dois módulos. As varreduras de segredo, SAST e workflow não estão no PATH, o que fica registrado como lacuna. O diff não toca workflow nem dependência.
