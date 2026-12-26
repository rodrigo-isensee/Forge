---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-area-credencial-em-todo-arquivo
commit: 595dc102b1d1555c825a661269e531a390c9e0e2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-24
---
# QA: v052, E900.67 (PR 1739)

- ci: 595dc102b1d1555c825a661269e531a390c9e0e2 verde

## Achados
- A1 (recomendado) bin/forge-check:7520 · o aviso de credencial diz arquivo e linha, mas não o que fazer: falta algo como "apague a linha, troque a credencial e salve de novo". Quem não programa não sabe o próximo passo. A frase já era assim na base.
- A2 (recomendado) bin/forge-check:7476 · com a preferência pessoal do git de juntar trechos (diff.interHunkContext), o aviso aponta a linha errada (3 em vez de 9). A recusa acontece do mesmo jeito, e a base faz igual.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.49: salvar área comum como na base | CT-01 | imagem, acento, espaço, aspas, vazio, apagado, renomeado | passou |
| E900.49: todo arquivo preparado lido como texto | CT-02 | atributo de binário, byte nulo, retorno de carro | passou |
| E900.49: recusa não salva nem envia e não mostra o valor | CT-02, CT-03 | arquivo novo e área já salva | passou |
| E900.49: aviso com nome e linha | CT-02, CT-03 | nome acentuado, com aspas, renomeado, teto de cinco achados | passou, com A2 |
| Recusa compreensível para quem não programa | CT-04 | leitura do aviso | parcial (A1) |

## Cenários e resultado real
Área, remoto e pasta pessoal descartáveis, pelas fixações de `tests/test_area_git_neutro.py`, com o `forge-check` do head e o da base 9bf23f7b. O valor falso foi montado em partes.

- **CT-01, salvar como hoje.** Três salvamentos seguidos (tudo novo; apagado e renomeado; renomeado com mudança): a mesma linha de saída e a mesma árvore no remoto, na base e no head. Nomes acentuados, com espaço, aspas e apóstrofo, imagem e arquivo vazio incluídos.
- **CT-01, diferença a favor.** Texto em latin-1: o head salva os bytes sem mudança; a base interrompia o comando com erro de decodificação.
- **CT-02, credencial em arquivo novo.** Texto comum, atributo `binary` e `-diff`, byte nulo, retorno de carro, fim de linha CRLF, nome acentuado, com aspas e com quebra de linha: o head recusa com nome e linha, sem o valor na saída, sem referência nova no remoto nem na área e com o preparo desfeito.
- **CT-03, área já salva.** Linha alterada e arquivo renomeado e alterado: acusa a linha 6, e nem a área nem o remoto avançam. Preferências pessoais de diff (sem prefixo, prefixo mnemônico, junção de trechos, detecção de cópia) não tiram a recusa. Apagar o arquivo que tem o valor é salvo normalmente.
- **CT-04, conserto.** Tirada a linha, o salvamento seguinte passa. A falha de leitura diz a causa e manda conferir com o `fsck`, um passo que pede alguém técnico.
- **Fora deste parecer como bloqueio:** limite de tamanho, texto de dois bytes por letra e falha da listagem têm etapa própria.

Acessibilidade e permissões de tela: não se aplicam (saída de linha de comando).

## Testes e mutantes
- `python3 -m unittest tests.test_area_git_neutro`: 16 verdes.
- `bin/forge-mutante --cobertura --base <Base-sha>`: cinco condições cobertas, uma isenta, nenhuma descoberta.
- Os 12 mutantes, conferidos por leitura, caem cada um pela asserção do comportamento que a guarda dele nomeia; o da decodificação cai porque o comando quebra no teste da imagem, que é o dano que a guarda evita. A rodada é a do CI: os dois jobs de mutação verdes no `commit:`.
- Isenção da condição antiga: correta, o papel dela passou à leitura do cabeçalho.

Vermelho antes do verde (`bin/forge-testes --vermelho 9bf23f7bd829 --modulos test_area_git_neutro`):

```
vermelho: base=9bf23f7bd829 head=2843fe3eeaba módulos=test_area_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-area-credencial-em-todo-arquivo.md, docs/reviews/v052-area-credencial-em-todo-arquivo.md, docs/security/v052-area-credencial-em-todo-arquivo.md
contagem: não prova (passa na base)=8; prova (asserção)=8
```

Os 8 que provam: falha de leitura, retorno de carro, byte nulo, conversor, nome acentuado, atributo de binário, nome entre aspas e linha que imita cabeçalho. Dos casos novos, imagem e segundo arquivo passam na base por serem de não regressão.

## Afrouxamento
**Afrouxamento real: não.** O PR lê mais conteúdo, e a leitura que falha passa a recusar. Nas comparações com a base, nada que ela recusava passou a ser aceito.

## CI
No `commit:`, suíte em 10 partes, instalação, verificações longas e as duas specs de mutação verdes. A `catraca` espera o rótulo do dono.
