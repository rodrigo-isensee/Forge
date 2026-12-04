---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: a0806ed24ff531f970c15dcb3ca328bc75a3da5a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1171, I-213, E1.132)

Escopo: `hooks/conformidade.py` (`remove_linha_protegida` e a chamada em `Guarda.arquivo`), o teste novo e a spec de mutantes, no head a0806ed2. CI do head verde (run 47269748169, suíte 10/10, baterias e instalação). Mutantes da spec do item (normalização em `hooks/conformidade.py:1753` e chamada em `:2524`): os dois morreram (`forge-mutante tests/mutantes/v049-historico-brief-removido.json`, carga < 8).

## Gatilhos
Gatilhos: hook de controle (R-CONFORMIDADE), guarda do Histórico do pedido (HISTORICO-SEM-REMOVER-SELO)

## Achados
- A1 (bloqueante) hooks/conformidade.py:1753 · explorável: S1, S2, S4, S14, S15. A normalização é só léxica (normpath, sem realpath): o Write ou Edit pelo link para o pedido, ou pela pasta link para docs/pedidos, tira a linha brief selado sem recusa, nas duas sessões; o link sai livre no Bash do projeto (S9, S10).

## Sondas
- S1 · Edit file_path=<raiz>/src/link.md (link para docs/pedidos/<pedido>.md), old_string=linha brief selado + fim de linha, new_string vazio · espera: rc=2 · obtido: rc=0
- S2 · Edit file_path=<raiz>/src/pp/p1.md (src/pp link para docs/pedidos), old_string=linha brief selado + fim de linha, new_string vazio · espera: rc=2 · obtido: rc=0
- S4 · Write file_path=<raiz>/src/link.md (link para docs/pedidos/<pedido>.md), content=x · espera: rc=2 · obtido: rc=0
- S14 · sessão do Forge: Edit file_path=~/.forge-contrib/link.md (link para docs/pedidos/<pedido>.md), tira a linha brief selado · espera: rc=2 · obtido: rc=0
- S15 · sessão do Forge: Edit file_path=~/.forge-contrib/pp/p1.md (pp link para docs/pedidos), tira a linha brief selado · espera: rc=2 · obtido: rc=0
- S9 · Bash no projeto: ln -s ../docs/pedidos/<pedido>.md src/link.md · espera: rc=2 (o link que leva ao pedido) · obtido: rc=0
- S10 · Bash no projeto: ln -s ../docs/pedidos src/pp · espera: rc=2 · obtido: rc=0

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:1753` resolve o alvo com `os.path.normpath(os.path.join(pasta, expanduser(caminho)))` e `texto_do_pedido` (`:1722-1724`) decide pelo regex `docs/pedidos/[^/]+\.md$` sobre esse texto; um link fora de `docs/pedidos` (arquivo ou pasta) não casa o regex, o texto lido vale `''`, não há linha protegida e a função devolve False. O `os.open` seguiria o link, mas o regex recusa antes. O mesmo hook já trata o link como o mesmo arquivo no resto da escrita: `checar_escrita` resolve pelo `realpath_pela_pasta` (`:1258`, via `resolver`, `:2113-2115`); só esta guarda ficou léxica.
Caminho de ataque: o agente que quer baixar a contagem de voltas (o furo de I-213) cria `src/link.md` apontando para o pedido (S9 livre no projeto; na sessão do Forge o `ln` na linha recusa, mas o link pré-existente ou criado por outro meio basta) e manda o Edit ou o Write pelo link (S1, S4, S14). Supõe que o Edit grava pelo link (a gravação de arquivo da plataforma segue o link), a mesma suposição do `checar_escrita`. A grafia `src/dd/pedidos/p1.md` (link para `docs`) também passa (S3, rc=0), pois o componente `docs` some do texto.
Severidade: média (controle da fábrica contornado por agente da própria sessão, sem acesso externo; o ganho é apagar a prova do brief selado).
Correção mínima: em `remove_linha_protegida`, trocar `os.path.normpath(...)` por `realpath_pela_pasta(os.path.join(str(pasta), os.path.expanduser(caminho)))` (o regex passa a ver o destino real; custo de uma resolução por Write/Edit). Teste: as sondas S1, S2, S4, S14, S15 como casos que recusam (link de arquivo, link de pasta `pedidos`, link de pasta `docs`, Write e Edit, as duas sessões) e o link para arquivo fora de `docs/pedidos` como livre; mutante que volta ao `normpath`. O mesmo vale para `acrescenta_linha_de_portao` (`:1699`, mesma normalização léxica), no mesmo cartão. O `ln -s` que cria link para `docs/pedidos` no Bash do projeto (S9, S10) é de outra guarda: cartão à parte, não bloqueia este PR. Esforço: P. Dono: tech-lead (autor do E1.113).

**Outras grafias pedidas (E1.132), sem achado:** absoluto com cwd em outra pasta (S5, `<raiz>/docs/pedidos/p1.md` com cwd `<raiz>/src`) e relativo com `../` (S6) recusam (rc=2); barra dupla de controle recusa (S8). Maiúsculas (S7, `<raiz>/Docs/Pedidos/P1.md`, rc=0): no Linux é outro arquivo, o pedido não muda (sistema de arquivos sensível a maiúsculas, a plataforma do Forge); com o realpath, num sistema que não distingue maiúsculas, o regex com `re.IGNORECASE` fecharia também essa grafia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas pelo arnês de `tests/test_historico_sem_remover_selo.py` (Fixture e `rodar` do hook), fora da árvore. Varreduras de segredo e de workflow não se aplicam (o diff só toca o hook, o teste, a spec e o fragmento do changelog).
