---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: c11f6ed64a5bee8d11b0af017f87673618835a27
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2429, PR 1540, PROMOVER-FRONTMATTER-LEITOR)

## Gatilhos
Gatilhos: controle da promoção develop -> homolog (conta dos pareceres em scripts/promover-homolog.py).

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:98 · explorável: S1. A guarda nova lê as linhas por splitlines, como frontmatter() (:82); o forge-check corta só no LF. Um CR solto, FF ou U+2028 antes do fechamento esconde `parecer: reprovado` com contrato 0 e o doc sai da conta (guarda da E1.1685 contornada).
- A2 (recomendado) scripts/promover-homolog.py:95 · não explorável: lista malformada (`[` sem `]`) é erro no forge-check e segue fora da conta, mas não esconde chave nenhuma; o forge-check docs do PR já a barra. Mesma classe do A2 do review.

## Sondas
- S1 · docs/reviews/antigo.md com frontmatter tipo review, contrato 0, `pedido: velho` + CR + `---` + LF + `parecer: reprovado`, depois `---`; promover-homolog --dry-run (idem com FF e U+2028 no lugar do CR) · espera: rc 1 com `parecer 'reprovado'` · obtido: rc 0, `fora da conta: docs/reviews/antigo.md`

## Detalhe dos achados
**A1.** Evidência: `scripts/promover-homolog.py:98` (`frontmatter_limpo` itera `texto.splitlines()`) e `:82` (`frontmatter` idem), contra `bin/forge-check:267` (`ler_frontmatter` corta só no LF, `split` pelo fim de linha). Para a entrada da S1, o `ler_frontmatter` devolve `contrato` 0, `pedido` com o CR e o `---` dentro do valor, e `parecer` reprovado, sem erro (o `.` da regex aceita o CR); o script vê o fechamento `---` logo depois do CR, não vê `parecer`, `frontmatter_limpo` dá limpo e o documento sai da conta. O diff afirma o critério do forge-check e o review registrou que a divergência que sobra só deixa o script mais estrito: a sonda mostra o contrário.

Caminho de ataque: um autor (agente com escrita na branch, ou alucinação dele) grava um parecer reprovado com `contrato: 0` e um separador de linha que não é LF antes do `---`; o forge-check docs não acusa erro (contrato 0 é ignorado), e a promoção, cuja guarda de contrato 0 com `parecer` (E1.1685) existe justamente para esse documento, o conta como livre. Ganho: parecer reprovado chega à homolog sem a promoção parar. Severidade: média (exige escrita na branch; derruba uma camada de defesa da promoção decidida pelo dono).

Correção mínima (no `frontmatter_limpo`, sem mexer no leitor comum): iterar as linhas cortadas só no LF (como o forge-check) e devolver `False` quando a linha, passada por `splitlines()`, dá mais de um pedaço. Separadores a cobrir, lista inteira: CR (U+000D), VT (U+000B), FF (U+000C), U+001C, U+001D, U+001E, NEL (U+0085), U+2028 e U+2029. Assim o documento cai no ramo de hoje e para com `parecer ''`. Teste: a entrada da S1 em subTest com os nove separadores, rc 1; arquivo com CRLF em todas as linhas segue fora da conta (aí os dois leitores concordam e cada linha dá um pedaço só), preso por teste. Mutante declarado para a guarda nova. Esforço: P. Dono: o autor do PR (etapa E1.2385).

Delta: o A1 está na guarda nova (`:98`), cuja função é aplicar o critério do forge-check; a mesma divergência já existia no `frontmatter` da base (`b6ae261d`), por isso a correção fica no `frontmatter_limpo`.

**A2.** Evidência: `bin/forge-check:283` acusa lista malformada; `frontmatter_limpo` não a confere. Sem ganho para quem ataca: não esconde `parecer` nem muda `contrato`, e o `forge-check docs` do CI do PR já reprova o documento (os erros de frontmatter saem mesmo com contrato 0, `bin/forge-check:312`). Severidade: baixa. Correção: conferir no mesmo laço que o valor que abre com `[` fecha com `]`. Esforço: P. Dono: o autor do PR.

## O que foi conferido sem achado
- A guarda nova só acrescenta um `and` ao ramo que tira o documento da conta (`:149`): toda falha nela cai nos ramos de hoje (`sem frontmatter` ou `parecer ''`), que param a promoção. Nada afrouxa o controle; as formas indentada, maiúscula e repetida param (testes do diff, rodados no CI).
- Com `frontmatter_limpo` verdadeiro, cada linha é `chave: valor` com chave sem `:`, e o `partition(":")` do leitor comum chega às mesmas chaves e valores: a única divergência de conjunto de chaves que sobra é a do corte de linha (A1).
- Mutantes do diff (`tests/mutantes/v049-promover-frontmatter-leitor.json` e o realinhado `tests/mutantes/v049-promover-contrato-zero.json`): job de mutação verde no CI.
- Sem segredo, rede, subprocesso novo nem entrada de fora do repositório no diff.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda S1 rodada pela própria classe de testes do script (repositório temporário, sem remoto real) e o `ler_frontmatter` do forge-check chamado com a mesma entrada. Varreduras de segredo e de workflow não se aplicam (diff sem configuração nem credencial).

- ci: c11f6ed64a5bee8d11b0af017f87673618835a27 verde
Run 49663447221 do Revisar-sha, concluído com sucesso; o descendente 04c348556de9ecb1eb764c5709c75bc01001589e (só docs/reviews/) também verde no run 49666630922, fora `bateria (espera parecer)`.
