---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 06413348c548e44523ec8342c9c57537a817888f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1488, corte C2 do COPIA-LEVE-DISCO, clone com a base de objetos), E1.2181

Gatilhos: controle do Forge (forge-copia), integridade de objetos git entre agentes, sandbox (pasta de estado fora do allowWrite).

Lido: `git diff 77b03e77..06413348` (bin/forge-copia, tests/test_forge_copia_base.py, mutantes, fragmento do changelog). CI do head 06413348 verde (suíte 10/10, instalação, catraca), só `bateria (espera parecer)` pendente, à espera deste parecer.

## Resumo
O clone confia na base pela marca `forge.conferida`, pela lista positiva da URL e pela ausência de link em `objetos/` e na base, e isso fecha: base sem marca, ilegível, como link, de origin fora da lista e o alternates reescrito na cópia (para a sombra) caem nos testes da classe `Clone`. A base de outro origin no mesmo `<id>` exige escrever na pasta de estado. A base só é confiável enquanto o sandbox não a escreve. O C1 confere isso a cada `base --atualizar` (`bin/forge-copia:815`), mas o clone não confere (`bin/forge-copia:840-855`). Com a pasta de estado liberada no allowWrite depois que a base ganhou a marca, o `--atualizar` recusa e o clone continua lendo a base. O blob trocado nela chega à árvore de trabalho da cópia de outro agente (S1). O alternates da própria base também não é conferido no clone (S2).

## Achados
- A1 (bloqueante) bin/forge-copia:840 · base_conferida não refaz o cruzamento pasta de estado × allowWrite do C1 (:815): com o estado gravável pelo sandbox, o atualizar recusa e o clone segue com --reference-if-able; blob trocado na base chega à árvore da cópia de outro agente (S1)
- A2 (recomendado) bin/forge-copia:847 · base_conferida aceita base com objects/info/alternates (que o conferir do C1, :861, recusa): o clone segue a cadeia e lê o objeto falso do alternates da base (S2); recuse a base com alternates, como o conferir

## Sondas
- S1 · com_base(); allowWrite [estado/forge/objetos] no settings.local.json; blob de f.txt trocado na base; base --atualizar; clone --branch melhoria/x · espera: atualizar rc 2 e clone sem --reference · obtido: atualizar rc 2 (se cruzam); clone rc 0 com --reference-if-able da base, f.txt falso
- S2 · com_base(); blob de f.txt tirado da base e gravado trocado em mal/objects; base/objects/info/alternates = mal/objects; clone --branch melhoria/x · espera: clone sem --reference (base com alternates não vale) · obtido: clone rc 0, --reference-if-able da base, f.txt 'falso'

## Detalhe dos achados
**A1.** Evidência: `bin/forge-copia:840-855` (base_conferida: URL, link e marca, sem o cruzamento) usada em `:966-969` (clone) e `:670` (sombra); o cruzamento existe só em `base_de_objetos` (`:813-816`). Caminho de ataque: um allowWrite (do repositório, do `settings.local.json` dele, do usuário ou do Forge) passa a cobrir a pasta de estado ou `objetos/` depois de a base estar marcada. O agente da sessão escreve um objeto com o nome do blob verdadeiro e outro conteúdo, ou troca o pacote, que a marca não reconfere. O clone de outro agente (o revisor, o QA) anuncia os refs da base como tidos e não baixa o objeto do origin. A árvore fica com o conteúdo falso, só visível como ` M` no status. O revisor revisa ou roda código que não é o do GitHub. É a fronteira que o C1 defende (`Veneno`, E1.2154). Severidade: alta (integridade entre agentes, exige allowWrite cruzado, que o próprio C1 trata como alcançável). Correção mínima: extrair o laço de `:813-816` numa função e chamá-la em base_conferida. O laço compara, nas duas direções e pelo caminho real, `realpath(estado())` com cada item de `livres_no_sandbox(topo)`: o repositório (topo), a pasta das cópias (`raiz()`) e o `sandbox.filesystem.allowWrite` de `<forge>/.claude/settings.json`, `<topo>/.claude/settings.json`, `<topo>/.claude/settings.local.json` e `~/.claude/settings.json`. Cruzou: sem base e com o aviso. No clone, o topo é o toplevel do repositório de onde roda (ou o `--origem` local); na sombra, o principal. Teste: o S1 nos 4 settings, cada um esperando o clone sem `--reference-if-able` e o aviso. Esforço: P. Dono: o autor do PR (forge-copia).

**A2.** Evidência: `bin/forge-copia:847-851` não olha `objects/info/alternates` da base; o `conferir` (`:861`) recusa esse arquivo só antes da marca. Caminho: quem escreve a base (mesma precondição do A1) põe o objeto falso num diretório ao lado e só um arquivo de texto na base. A barreira é de defesa em profundidade, mas é barata e é a que o próprio brief promete (base com alternates reescrito não entra no clone). Correção mínima: em base_conferida, `os.path.lexists(<base>/objects/info/alternates)` ou `<base>/objects` como link devolvem (None, motivo). Teste: o S2. Esforço: P. Dono: o autor do PR.

**Sombra do varrer --apagar.** Conferida: na cópia por clone, o `comum` é o do principal (`remover` passa `dados[1]`). A URL da base sai da config protegida do principal (`:668`, `--file` sem include), não da cópia. Uma base de outro origin só traria objetos verdadeiros pelo hash, e a base entra no alternates da sombra antes de `dados` e `comum`. O teste `test_limpar_e_a_sombra_do_varrer_contam_o_commit_que_so_a_base_tem` prova o caso do alternates da cópia quebrado. Sem a base conferida, o objeto falta e a cópia fica (falha fechada). O A1 vale também aqui: com a base envenenada, a sombra a lê primeiro.

**Riscos residuais (sem achado).** (1) O alternates da cópia continua seguido em cadeia pela sombra, e o git procura nos pacotes de todos os alternates antes dos soltos, pela data. Um pacote forjado no alternates da cópia poderia sobrepor o da base, mas só muda o veredito sobre a própria cópia do agente, que ele já pode apagar: nenhum ganho. O texto "o alternates reescrito na cópia não muda o veredito" vale para o alternates quebrado, que é o testado. (2) A pasta de estado é uma só para todos os projetos. O allowWrite de outro projeto que cubra `~/.local/state` não é visto pelo cruzamento do repositório corrente, nem no C1. É de configuração do dono e fica registrado aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais na cópia de revisão, sobre o arnês de `tests/test_forge_copia_base.py` (remoto falso por file://, pasta de estado temporária), sem rede nem sistema externo. As ferramentas de varredura (segredos, SAST, workflows) não estão no PATH desta estação, e isso fica registrado como lacuna. O diff não toca workflow nem dependência.
