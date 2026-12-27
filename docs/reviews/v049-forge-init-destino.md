---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-destino
commit: 9f307710a65747d867d50de5d87aed36a0599924
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049 (E1.4061, PR 1828, E1.4060)

- ci: 9f307710a65747d867d50de5d87aed36a0599924 verde

Run 52040583519 (head 9f307710): suíte 10/10, mutação da spec do diff, instalação, teto de pulados, verificações longas e python 3.14 verdes; catraca e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.

## Escopo conferido
Diff inteiro de `91917c8c..9f307710` (dois commits, 4 arquivos), por instância que não escreveu o código.
- `bin/forge-init:49-65`: a conferência do destino vem logo depois de resolver o caminho, antes de qualquer leitura de conteúdo ou gravação no projeto. A recusa sai com código 2, diz qual é o caminho a usar e que nada foi mudado.
- `bin/forge-init:212-217`: o bloco do sandbox só mudou de lugar, para depois das recusas; o texto é o mesmo, e nada entre a posição antiga e a nova usa `sandbox_ok`, `sandbox_novo` ou `sandbox_oferta`. O settings da pessoa segue aceito como antes.
- `bin/forge-init:328`: a conferência de hooks ativos passa a contar também o hook que é link; o resto da decisão sobre o `core.hooksPath` não muda.
- Quem chama: o `forge-adotar` passa a raiz resolvida pelo git e trata código diferente de zero; a skill `iniciar-projeto` passa `.`. Nenhum precisa mudar.
- Tamanho (H1): cerca de 25 linhas de código. Fragmento em `changelog.d/` presente, `CHANGELOG.md` intocado.

## Testes e mutantes
- `python3 -m unittest tests.test_forge_init_destino`: no head, 7 testes, OK. Os mesmos testes contra o `bin/forge-init` da base: 3 falham e 4 passam, como o PR declara. As três falhas são pelo motivo certo: código 0 onde se espera 2, prazo de 20 s estourado na leitura antecipada e aviso de hook ativo ausente.
- `bin/forge-mutante --cobertura --base 91917c8c`: as 7 guardas do diff cobertas; `--conferir`: o trecho de cada spec está no lugar. A execução dos mutantes é a do CI, verde; não a repeti aqui.
- `shellcheck bin/forge-init`: sem achado.
- À mão, em pasta descartável e com HOME falso: caminho relativo, destino `.`, barra no fim e pasta aninhada são recusados sem gravar; subpasta com espaço no nome instala; projeto já instalado, rodado de novo, fica com os arquivos iguais.

## Achados
- A1 (recomendado) bin/forge-init:60 · a conferência percorre o caminho como foi digitado; falta um caso de caminho indireto, com teste próprio. Não é regressão: a develop se comporta igual. O caso vai no relatório do review, para a segunda parte do cartão.
- A2 (recomendado) changelog.d/v049-forge-init-destino.md:2 · o fragmento só cita o destino; falta dizer que o hook ativo por link passa a contar como ativo, mudança que a pessoa percebe na saída do comando.

## Sondas

## Parecer
Aprovado no head 9f307710. O destino é conferido antes de ler ou gravar, a recusa orienta quem usa, e projeto comum, subpasta comum e projeto já instalado seguem iguais. Os dois achados são recomendações e não seguram o merge. Segurança e QA seguem em paralelo, pelo `forge-check pr`.
