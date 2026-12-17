---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-codigo-em-selo-base
commit: 74816ccee4d9805659831ecfe3d8f0dfd2b8b211
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2650, PR 1574, `--codigo-em` no selo e no Base-sha)

## Achados

- A1 (recomendado) bin/forge-check:12011 · `url_do_origin` só tira a barra e o `.git` finais: o clone do controle por SSH e o controle por HTTPS (ou com caixa diferente no host) não empatam e o B4 deixa passar. Não bloqueia: o A4 (`repositorio_conferido`) e o `.git` comum seguem barrando. Sugestão: cartão para normalizar esquema e host.

## Sondas

## Parecer
Aprovado. Revisado na cópia própria (`forge-copia clone ... --revisao`, head 74816cce), diff contra a base `4f3c48d6`: 71 linhas de código em `bin/forge-check` (dentro do teto H1, um comportamento: o selo e o gerar leem o repositório do código), fragmento em `changelog.d/`, ameaças do E1.2643 e três specs novas de mutante; as duas specs antigas editadas só realinham o `de`/`para` à nova assinatura (o mutante segue o mesmo).

Escopo (E1.2648): `shas_fora_da_base` procura no código só o sha da linha canônica da cópia do parecer (`molde_da_copia_do_parecer` com o Revisar-sha, `fullmatch`), e exige que ele seja ancestral do Base-sha ou de `refs/heads/<branch>` do código; sha que não existe não é ancestral, e a reprova sai sem sugerir a marca de fora. As outras linhas seguem na raiz, como antes (A7). `repositorio_conferido` amarra o `Repositório:` do cabeçalho ao `Repositório de código:` do pedido, com falha fechada para a declaração ilegível; o motivo dele no `avaliar_brief` é descartado, mas aí o `codigo` fica `None` e a linha cai na conferência da raiz, que reprova (falha fechada). `prefixo_da_base` é a mesma função no gerar e no selo (B5), só com a ref completa `refs/remotes/origin/<base>` (B3), sem fallback à raiz (B2).

Leitura: funções curtas, nomes claros, docstrings com a etapa; sem código morto. Testes (`tests/test_selo_repositorio.py`, A1 a A8 e B1 a B6) exercitam o ramo de falha de cada guarda pelo `brief selar` real; rodados aqui em ambiente limpo: 70 testes OK. `forge-mutante --cobertura --base 4f3c48d6`: toda condição mudada tem mutante declarado; `--conferir`: trechos no lugar. A mutação local não rodou (a máquina acima do teto de carga, rc 2); vale a do CI, verde nas 5 specs do diff no run 50107931116.

afrouxamento real: não. A catraca pede o rótulo só porque o diff toca `bin/forge-check` (controle), não por queda de asserção. Pelo critério do dono: o sha só no código sela (A1), o inexistente nos dois segue recusado (A2) e nada o aceita sem `merge-base --is-ancestor` no código, que falha para sha inexistente (A3); a mudança ainda acrescenta recusas (B4, A4).

CI do Revisar-sha, run 50107931116 no `74816cce`: suíte 10/10, bateria (passos, python 3.14, verificações longas), instalação, mutação (lista e as 5 specs), teto de pulados e árvore provada verdes; a catraca espera o rótulo, fora da prova (G3).

- ci: 74816ccee4d9805659831ecfe3d8f0dfd2b8b211 verde
