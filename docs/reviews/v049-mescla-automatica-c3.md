---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 39d23f33b1672d8872510026551b8f909257c6c1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2783, PR 1586, 3º corte da mescla automática, RB5), revalidação da volta 5

Revalidação no head `39d23f33`, 5ª rodada. Li só o delta do `forge-check parecer delta docs/reviews/v049-mescla-automatica-c3.md`, intervalo `8f759d1d..39d23f33`. No domínio entra só `tests/mutantes/v049-mescla-automatica-c3-2.json`, com 3 mutantes novos. Não há mudança de código nem de teste.

afrouxamento real: não. A volta só declara mutantes para guardas que já existiam. Nenhuma guarda, teste ou regra muda.

## Parecer
Aprovado. Os três bloqueantes da volta 4 estão resolvidos: cada guarda nova da volta 4 agora tem um mutante declarado, com o teste que o mata.

**Spec.** As três entradas novas reproduzem as trocas que pedi na rodada anterior:
- `bin/forge-fechar:2647`: a escolha do parecer pelo `validar_documento` trocada por `ler_frontmatter`. Deve morrer pelo teste do `contrato: 0` mais novo contra o vigente com aceite do dono.
- `bin/forge-fechar:2666`: o `if` do `pareceres_divergentes` desligado. Deve morrer pelo teste dos pareceres divergentes da mesma branch.
- `bin/forge-fechar:2686`: o `|| die` da divergência trocado por `echo`. Deve morrer pelo mesmo teste dos divergentes.

O texto `de` de cada uma aparece uma única vez em `bin/forge-fechar` do head (conferi com `grep -nF`: linhas 2647, 2666 e 2686). A spec vai a 12 mutantes, abaixo do teto de 16.

**Ferramentas (citadas, sem refazer).** No run de CI do head (50288823407), o job "mutação (specs do diff)" desta spec registra as três trocas como "morreu", nas linhas 2647, 2666 e 2686. Os outros mutantes da spec também morreram. O `bin/forge-mutante --cobertura --base 3bece30f` no head dá as três linhas como "coberta". Ele lista ainda a 2650 como "texto sem mutante": é um `achados.append`, sem ramo de erro, então não é guarda.

- ci: 39d23f33b1672d8872510026551b8f909257c6c1 verde
Run 50288823407: completed/success no head. Só ficou de fora o `bateria (espera parecer)`, que espera este parecer.
