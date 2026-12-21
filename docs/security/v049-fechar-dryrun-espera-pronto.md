---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-espera-pronto
commit: e0579ebbc49081d99ce23b100fa01b47f796c4cf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-fechar-dryrun-espera-pronto (E1.3239, PR 1648), revalidação

Volta por delta: `forge-check parecer delta` de ed34ec99 a e0579ebb (revalida: sim). A rodada anterior (aprovado, sem achados) fica no git.

## Gatilhos
Gatilhos: controle do Forge (script de merge `bin/forge-fechar`, R-SEGURANCA), só no texto do ensaio e do cabeçalho.

Delta lido (domínio): `bin/forge-fechar` (cabeçalho, linhas 16-17, e o ramo `seco=1`, linhas 2335-2340) e `tests/test_fechar_dryrun_pronto.py`.

Verificado:
- Texto das três esperas: só `echo`; a expansão `$((3 * espera))` (bin/forge-fechar:2337) usa o `espera` já normalizado por `faixa --espera` (bin/forge-fechar:352, só dígitos, até 5, de 0 a 7200, base 10): no máximo 21600, sem avaliação de expressão vinda do argumento nem estouro.
- Guarda nova `if [ "$automatico" = 0 ]` (bin/forge-fechar:2336): a variável nasce 0 (bin/forge-fechar:228) e só `--disparo` a liga (bin/forge-fechar:242); com `set -u` (bin/forge-fechar:145) não há variável indefinida. Só escolhe a frase do plano; nenhum ramo chama `gh` nem muda estado.
- Linha do `--disparo` (bin/forge-fechar:2339): coerente com a rodada real, que recusa o rascunho no 3c (bin/forge-fechar:2749) e no 6 (RB3, bin/forge-fechar:2968) antes do `gh pr ready` (bin/forge-fechar:2975). O plano não promete afrouxar nada.
- Teste: 4 testes do arquivo rodados local, OK. CI do head e0579ebb: todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.

## Detalhe dos achados
Sem achado de segurança. Observação de texto, fora do domínio (vai ao `tech-lead` se ele quiser): com `--disparo`, o rascunho já aberto para no 3c, não no 6; o "para no passo 6" do plano descreve só o que volta a rascunho depois do 3c.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste do arquivo rodado local; o varredor de segredos não está no PATH (lacuna; o delta não traz credencial).
