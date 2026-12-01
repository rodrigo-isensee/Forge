---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: d6287dd7fb13ac2656529a8c4c2e0441fec6a959
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1075, P1 do aprendizado com os erros, E14.887), revalidação da volta 2

Volta por delta (`docs/regras/R-REVIEW.md`): li só `forge-check parecer delta` (459cebee..d6287dd7): no domínio, `bin/forge_erros.py`; `tests/test_forge_erros.py` e `tests/mutantes/v048-forge-erros-8.json` ficam fora. A rodada anterior está no git.
- ci: d6287dd7fb13ac2656529a8c4c2e0441fec6a959 verde

CI: `gh pr checks 1075` / `gh run view 46647870049` (headSha d6287dd7, completed success): suíte 1/10 a 10/10, baterias, instalação e catraca em success; os jobs de push na develop em skipped. Rodado aqui: `python3 -m unittest tests.test_forge_erros` (26 OK) e a S3 de novo, abaixo.

Gatilhos: controles-do-forge (portão de promoção da regra 1, chamado no P4 e no P6), entrada-nao-confiavel (Histórico dos pedidos e retros de erros)

Estado dos anteriores:
- A1 e A2: resolvidos na rodada anterior; o delta não toca `:23`, `:63` nem `:80`.
- A3 resolvido: `bin/forge_erros.py:106` dá o motivo `depois do fim da janela` a todo erro depois do fim da anterior (ou do início) e até `agora()` que fique depois do fim declarado. A S3 refeita no head (agora 2027-01-01, erro 2026-12-05 10:00) deu, para 0.48.6 e 0.48.7, `erro p@2026-12-05 10:00#c438dc12: depois do fim da janela (<versão>)` em vez de `[]`. A variante (fim de 0.48.6 antes do fim de 0.48.5) também recusa. Prova: `test_erro_depois_do_fim_e_ate_agora_recusa`.

Outra porta: não abriu. Os limites conferidos: fim igual ao minuto do erro conta o erro dentro (`fora da retro`); fim um minuto antes recusa; o fim que cobre o erro cai no fluxo antigo. O erro com data depois de `agora()` fica fora (o teste fixa isso). Não é porta nova: quem consegue pôr data no futuro numa linha do Histórico também consegue apagá-la, e isso o portão nunca viu. Sem essa exclusão, uma linha com data no futuro travaria a promoção até a data, porque o fim no futuro é recusado (A1). `linha_do_pr_main` (`:140-144`) não usa os novos motivos como portão; o portão segue `falta_na_retro`.

Riscos aceitos: nenhum. D1 (autoria declarada da retro) segue como decisão em aberto do desenho.
Ferramentas: varredura de segredos e SAST não estão no PATH desta estação (lacuna registrada). O delta não tem credencial nem configuração.
