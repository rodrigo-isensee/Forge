---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-apaga-copia
commit: 3ea019f0487838b565341b90bcb4f0b4a1927e2f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, brief diz que a cópia sai pelo forge-copia (PR 1892, E1.4193, corte 6)

Revisão da etapa E1.4204, por instância que não escreveu o código, no diff de 28756934c2ee1297a40d05eae43ea6ee6d75dcc9 a 3ea019f0487838b565341b90bcb4f0b4a1927e2f.

## Achados
- A1 (recomendado) bin/forge-check:12493 · A frase soma 116 caracteres a todo brief com cópia. Dos 300 briefs mais recentes do pedido, 15 têm de 9885 a 10000 e passariam do teto, com recusa no selo. Sugestão: parar em "nunca por `rm`" e deixar o motivo só no comentário, o que poupa cerca de metade.

## Parecer
Aprovado. O diff faz o que o corte 6 pede, num comportamento só, com 10 linhas mudadas no código.

- **Quatro formas da linha:** todas levam a mesma constante, uma vez: cópia do repositório de código à parte (bin/forge-check:12502), já criada (12609), nova do parecer (12613) e nova do código (12617). Não há quinta forma em `montar_brief`.
- **Testes:** a classe `BriefDizComoACopiaSai` passa no head (4 testes, OK). Cada teste confere a frase uma única vez na linha da cópia; os que geram o brief conferem também que `rm` não aparece em outro ponto dele. A forma do código à parte é testada na função, com e sem parecer.
- **Mutantes** (`tests/mutantes/v049-brief-apaga-copia.json`): os 5 morreram no job de mutação do CI (linhas 12493, 12502, 12609, 12612 e 12616). Cobrem a proibição e a presença da frase em cada forma.
- **Tamanho do brief:** cabe no caso comum (mediana de 7468 caracteres, teto de 10000). A frase não corta outra regra: o gerador não encurta seções, só avisa, e o selo recusa. O custo é de quem já estava perto do teto (A1).
- **Risco declarado, aceito:** `molde_da_copia_do_parecer` compara a linha inteira com a que o gerador produz. Sonda no head: a linha nova passa e a linha sem a frase é recusada com "gere o brief de novo". Só alcança brief de parecer com repositório de código à parte, gerado antes e selado depois. Falha fechada, com a saída escrita na mensagem.
- **Coerência com a ferramenta:** o `forge-copia limpar` confere a cópia antes de apagar e a mantém inteira se há mudança, commit fora da origem ou item aberto (bin/forge-copia:1562). A frase diz por onde a cópia sai, não manda apagar antes da hora.

- afrouxamento real: não

Motivo: nenhuma conferência, recusa ou teto muda; o brief ganha uma proibição e o molde do parecer passa a exigir também a frase nova. O rótulo é pedido só porque `bin/forge-check` é arquivo protegido.

Não verificado: a sobra da pasta depois do `rm` no sandbox (a medida que originou o corte a dá como prova indireta) e o efeito da frase no número de pastas que sobram.

- ci: 3ea019f0487838b565341b90bcb4f0b4a1927e2f verde
