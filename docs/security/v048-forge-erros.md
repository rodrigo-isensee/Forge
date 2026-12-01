---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: 459cebee5fd11acffbd5edf09f209a25a2b134c6
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1075, P1 do aprendizado com os erros, E14.887), revalidação

Volta por delta (`docs/regras/R-REVIEW.md`): li só `forge-check parecer delta` (003a911d..459cebee, sem a base): `bin/forge_erros.py` e `bin/forge-testes`; os testes e mutantes do delta ficam fora do domínio. A rodada anterior está no git.
- ci: 459cebee5fd11acffbd5edf09f209a25a2b134c6 verde

CI: `gh pr checks 1075`, run 46642332208 (headSha 459cebee, completed success): suíte 1/10 a 10/10, bateria, instalação, catraca e árvore em pass; os jobs de push na develop em skipping. Rodado aqui: `python3 -m unittest tests.test_forge_erros` (25 OK) e as sondas abaixo.

## Gatilhos
Gatilhos: controles-do-forge (portão de promoção da regra 1, chamado no P4 e no P6), entrada-nao-confiavel (Histórico dos pedidos e retros de erros)

Estado dos anteriores:
- A1 resolvido: `bin/forge_erros.py:80` recusa o fim depois de `agora()`; `janela()` relê a anterior por `retro()` (`:102-104`), então a retro anterior com fim no futuro também recusa. Prova: `test_fim_da_janela_no_futuro_recusa_aqui_e_na_anterior`. O relato do autor confere: a S2 antiga recusa primeiro pela anterior (fim 2099) e só com ela corrigida recusa por "fora da retro".
- A2 resolvido: `:23` e `:63` saneiam o nome por `FORA_DO_NOME`; controle e bidi (U+202E) viram `?`, e a chave com `?` não casa com a `LINHA_DA_RETRO` (`:22`), falha fechado. Prova: `test_nome_do_pedido_com_controle_sai_saneado_na_chave`; sonda local com U+202E deu `a?b@`.
- `bin/forge-testes`: só o mapa de testes (o workflow sem leitor cai na suíte completa); sem efeito no portão.

## Achados
- A3 (bloqueante) bin/forge_erros.py:106 · explorável: S3. Outra porta, a mesma de A1 pelo outro lado: o fim no passado e antes do erro deixa a janela vazia; a cadeia de retros com fim atrás do erro o tira de toda janela. Recusar erro anotado depois do início da janela e até agora() que fique depois do fim.

## Sondas
- S3 · erro 2026-12-05 no Histórico; erros-0.48.5 janela 11-01 a 11-30; erros-0.48.6 janela 11-30 23:59 a 12-01 00:00; erros-0.48.7 janela 12-01 00:00 a 12-01 00:01; agora 2027-01-01; falta_na_retro 0.48.6 e 0.48.7 · espera: erro fora da janela · obtido: [] e []

## Detalhe dos achados
**A3.** Evidência: `bin/forge_erros.py:105-106` só conta o erro entre o fim da anterior (ou o início) e o fim declarado; nada exige que o fim cubra o que foi anotado até a promoção. A1 fechou o fim no futuro; o fim no passado passa (`:80`). Caminho: quem grava a retro (autoria declarada, D1 do desenho) põe o fim antes do último erro; a promoção passa com a retro vazia, e a versão seguinte faz o mesmo andando um minuto, então o erro não cai em janela nenhuma (S3: 0.48.6 e 0.48.7 vazias, `linha_do_pr_main` diz "0 anotados"). Variante: fim antes do fim da anterior dá janela vazia (sonda local, `[]`). O efeito é o de A1: a ordem do dono (promoção só com a retro dos erros da versão) deixa de valer. Severidade: alta para o portão; hoje sem chamador. Correção mínima: em `janela()` ou `falta_na_retro()`, o motivo `erro <chave>: depois do fim da janela (<versão>)` para todo erro com data depois do fim da anterior (ou do início) e até `agora()` que fique depois de `r["fim"]`; isso fecha também a janela que termina antes da anterior. Teste: S3 e a variante como casos, mais um mutante que tira a nova condição. Esforço P. Dono: tech-lead (autor do P1). Substitui o cartão do P4 da rodada anterior (que dizia "adia"): a sonda mostra que o erro não é adiado, some.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. D1 (autoria declarada da retro) segue decisão em aberto do desenho.
Ferramentas: varredura de segredos e SAST não estão no PATH desta estação (lacuna registrada); o delta não tem credencial nem configuração.
