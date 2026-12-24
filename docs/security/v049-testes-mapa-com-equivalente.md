---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-com-equivalente
commit: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1704, mapa da spec com mutante equivalente, E1.3552)

- ci: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-testes`, chamado pelo `.githooks/pre-push` no modo de afetados e pelo `bin/forge-mutante --base` no CI).

## Conclusão
Aprovado, sem achado. Li o diff inteiro contra a `develop` e quem consome o plano: `.githooks/pre-push:587`, `bin/forge-mutante:1849` e `scripts/conferir-reversao.py`.

**Uma spec mal-intencionada escapa dos testes afetados só por se declarar equivalente?** Não.
- A spec só de equivalentes sem `testes` segue sem mapa e pede a suíte completa (`bin/forge-testes:680`).
- Na spec mista, só o equivalente sem `testes` deixa de contar (`bin/forge-testes:667`); os testes de todos os outros mutantes entram no plano. O equivalente com `testes` conta como antes.
- O `test_forge_mutante`, que confere toda spec, entra sempre no plano da spec (`bin/forge-testes:508`).
- A declaração não dá ao autor da spec poder novo: ele já escolhia quais testes citar, e uma citação qualquer já bastava para ter mapa.
- O plano local não é portão: a suíte inteira roda no CI do PR e é exigida para o merge.

**Há afrouxamento real?** Não. Nenhuma regra, trava, limiar ou teste protegido muda. O que encolhe é a seleção local de 20 specs, que passam da suíte completa para o plano dirigido.

**A mutação do CI perde teste?** Não. Ela usa o mesmo plano para limitar os testes declarados (`bin/forge-mutante:1869`), então o PR a alcança. Nas 20 specs que ganharam mapa, nenhum mutante perdeu teste: os módulos citados pela própria spec estão sempre no plano.

## Provas executadas
- Comparação da base com o head em 513 specs sintéticas (19 valores de `equivalente`, 9 de `testes`, sozinho ou junto de um mutante comum): 6 mudaram de mapa, todas aceitas pelo `validar_spec` do `forge-mutante`, com equivalente sem `testes` e ao menos um mutante comum. Nenhuma spec inválida ganhou mapa.
- As 2.077 specs do head: sem mapa, 21 na base e 1 no head; 20 mudaram, e nenhuma que já tinha mapa o perdeu ou mudou.
- Os 5 testes de `SpecComEquivalente` passam na minha cópia. No CI deste commit (run 51508439527), a suíte está verde nas 10 partes e os 7 mutantes da spec do item morreram.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. O `gitleaks` não está no ambiente desta revisão; li o diff e não vi segredo.
