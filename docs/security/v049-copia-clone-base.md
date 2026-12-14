---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 6db05c5ac863b36b36c4eb5dccb9c34d7dc17982
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1488, C2 do COPIA-LEVE-DISCO), volta 1, E1.2197

Gatilhos: controle do Forge (forge-copia), integridade de objetos git entre agentes, sandbox (pasta de estado fora do allowWrite).

Delta lido (`forge-check parecer delta`): `06413348..6db05c5a`, `bin/forge-copia` (cruza_o_sandbox, base_conferida, sombra, clone com `--no-checkout`), `tests/test_forge_copia_base.py` e os mutantes. A rodada anterior fica no git. CI do head 6db05c5a verde (suíte 10/10, mutação, instalação, catraca).

## Resumo
O A2 está fechado. O A1 está fechado quando o clone roda de dentro do repositório do projeto, também de uma subpasta (S1). O topo novo (`:979`) sai da pasta corrente. Rodado de fora de um repositório, ou de dentro da cópia do próprio agente (que não tem o `settings.local.json`), com `--origem` https (o uso real), o clone não vê o allowWrite do projeto e segue com a base envenenada (S3, S4). O teste novo só cobre o `--origem` local.

## Achados
- A3 (bloqueante) bin/forge-copia:979 · explorável: S3. O topo do cruzamento é o da pasta corrente: de fora do repositório ou da cópia do agente, com --origem https, o allowWrite do settings.local.json do projeto não é visto e o clone usa a base envenenada (A1 só fecha no repositório)

## Sondas
- S1 · com_base(); allowWrite [estado/forge/objetos] no settings.local.json do principal; base --atualizar; blob de f.txt trocado na base; clone de dentro do principal · espera: atualizar rc 2, clone sem --reference · obtido: atualizar rc 2; clone rc 0, ref None, f.txt 'do remoto', aviso se cruzam
- S2 · com_base(); blob de f.txt só em mal/objects, trocado; base/objects/info/alternates = mal/objects; clone · espera: clone sem --reference · obtido: clone rc 0, ref None, f.txt 'do remoto', aviso alternates
- S3 · como S1, mas os.chdir(home) (fora de repositório) e clone --origem https://github.com/<dono>/<repo> · espera: clone sem --reference e o aviso · obtido: clone rc 0, --reference-if-able da base, f.txt 'falso', sem aviso
- S4 · como S3, mas os.chdir(<cópia do agente, clonada antes>) · espera: clone sem --reference e o aviso · obtido: clone rc 0, --reference-if-able da base, f.txt 'falso', sem aviso

## Detalhe dos achados
**A1 (anterior, bloqueante): fechado no repositório, aberto fora dele (vira A3).** `cruza_o_sandbox` (`bin/forge-copia:795`) é a mesma conta do C1, chamada em `base_conferida` (`:855`), no clone (`:979-980`) e na sombra (`:670`, topo = o principal). Provas: S1 e S5 (subpasta com o `settings.local.json`, ref None) na sonda `sonda_c2v.py`, e o teste `test_pasta_de_estado_que_o_sandbox_escreve_nao_vale_no_clone_em_todo_settings` nos 4 settings.

**A2 (anterior, recomendado): fechado.** `bin/forge-copia:860-861` recusa `objects/info/alternates` (por `lexists`) e `objects` como link. Prova: S2 e `test_base_com_alternates_ou_objects_como_link_nao_e_referencia`.

**A3.** Evidência: `bin/forge-copia:979` usa `git rev-parse --show-toplevel` da pasta corrente (vazio fora de repositório vira a pasta corrente) e `:980` só soma o `--origem` quando ele é pasta local. O sandbox da sessão vem do projeto onde a sessão abriu, não da pasta corrente do comando. Caminho de ataque: a mesma precondição do A1 (um allowWrite do projeto, no `settings.local.json` não versionado, cobre a pasta de estado). O agente com escrita troca um objeto da base. O revisor ou o QA roda `cd <a própria cópia> && forge-copia clone ... --origem https://...` (as cópias nascem do remoto, sem o `settings.local.json`) ou roda de uma pasta fora de repositório, como `~/.forge-contrib/wt`. O cruzamento lê só o `settings.json` versionado da cópia, o do Forge e o do usuário. A cópia sai com o conteúdo falso (S3, S4). Severidade: alta (a mesma do A1). Correção mínima: dentro do sandbox (`SANDBOX_RUNTIME`), a base não vale se o próprio processo pode escrever nela, o que independe da pasta corrente e de qual settings deu o allowWrite. Em `base_conferida`, `os.access(p, os.W_OK)` verdadeiro para a pasta de estado, para `objetos/` ou para a base devolve (None, motivo) com "se cruzam". O bind somente leitura do sandbox faz o `access` dar falso, conferido nesta estação: falso para `~/.local/state/forge`, verdadeiro para `~/.forge-contrib`. Mantenha o cruzamento pelos settings para o processo fora do sandbox. Teste: S3 e S4 com o `os.access` simulado como verdadeiro sob `SANDBOX_RUNTIME=1`, cada um esperando ref None e o aviso. Esforço: P. Dono: o autor do PR (forge-copia).

**Clone `--no-checkout` (`:983`).** Sem efeito na segurança: a árvore só é gravada pelo `switch` do ponto pedido, já com os objetos lidos da base ou do origin.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Os riscos residuais da rodada anterior continuam (o allowWrite de outro projeto e os pacotes do alternates da cópia na sombra). As sondas rodaram localmente na cópia de revisão, sobre o arnês de `tests/test_forge_copia_base.py`, sem rede: `/tmp/claude-0/s/319851714784/scratchpad/sondas2/sonda_c2v.py`, herdando a classe `Clone` (22 testes OK). As ferramentas de varredura (segredos, SAST, workflows) não estão no PATH, e isso fica registrado como lacuna. O diff não toca workflow nem dependência.
