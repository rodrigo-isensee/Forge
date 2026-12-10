---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-rc3
commit: 8dc90a5b739d5fe7c774170ed61c973d116389ff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.515, PR 1218, classe C)

Diff `181afe19..8dc90a5b`: `.githooks/pre-push` (+6, trecho do dono, commit 8dc90a5b), `tests/test_pre_push_afetados.py` (+52, classe `EsperaDoRotulo`), `tests/mutantes/v049-prepush-rc3.json` (M1 a M4), `changelog.d/v049-prepush-rc3.md`. Desenho: `docs/arquitetura/v049-prepush-rc3.md` (E1.440, opção B), na raiz dos pedidos.

- ci: 8dc90a5b739d5fe7c774170ed61c973d116389ff verde
- checks lidos: `gh pr checks 1218`, run 47533368143 no head: suíte 1..10/10, instalação, verificações longas, passos, catraca (conferência), árvore já provada e teto de pulados em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`
- trecho do dono igual ao desenho: o bloco em `.githooks/pre-push:676-681` é, byte a byte, o diff do PR 1 do desenho, logo depois de `gravar_duracao` e antes do `if [ "$rc" -ne 0 ]`, que ficou intacto (a spec `v0451-suite-morta` segue casando)
- o testado é o enviado: os `de` de M1 a M4 aparecem uma vez cada na fonte do head (contagem lida com `str.count`), e o T1 exige a mensagem e o `exit 3` desse texto
- desenho contra o código: `completa` só vira 0 no ramo `afetados` (`:598`), onde a suíte é o `bin/forge-testes --afetados`, que é quem devolve 3 (`desfecho`, `bin/forge-testes:783`); o envio curto (`curta=1`) e a suíte inteira ficam com `completa=1` e seguem falha; `nada=1` troca a suíte por `true` (rc 0), então o M4 é mesmo equivalente; o 3 sai antes do `anotar`, sem `.dirigida` nem `.verde`, e o git aborta o envio com qualquer saída não zero: não afrouxa
- testes afetados: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pre_push_afetados` no head: 39 testes OK; T1 cobre a espera (rc 3, `pre-push: espera`, sem `causa=` nem `falharam`, sem prova), T2 e T3 os ramos de falha das duas guardas (M2 e M3); M1 cai no T1 pelo código 1. Mutantes não rodados nesta máquina (brief): ficam com o QA
- tamanho: 6 linhas de código no item (o resto é teste, spec e fragmento), um comportamento, dentro do H1

## Achados
- A1 (recomendado) changelog.d/v049-prepush-rc3.md:2 · o texto diz que o PR espera o dono aplicar o trecho, o que deixou de valer no 8dc90a5b e vai à release assim; descreva o comportamento (no plano dirigido o pre-push sai 3 com `pre-push: espera`, sem prova); a docstring de `EsperaDoRotulo` também ficou no futuro

## Parecer
Aprovado. O trecho do dono é o do desenho e é o que os testes e a spec exercitam; a espera fica separada da falha e do verde sem tocar o bloco de falha, cada guarda nova tem teste do ramo de falha e mutante declarado, e o CI do head está verde. O A1 é texto e vira cartão.
