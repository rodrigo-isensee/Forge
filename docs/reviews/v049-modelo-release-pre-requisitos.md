---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-release-pre-requisitos
commit: 54ec6606cc91438625b6459342c790025ceee310
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (BRIEF-RELEASE-PRE-REQUISITOS-DA-MARCA, PR 1375)

Etapa E1.1250, brief v049-tech-lead-699, head 54ec6606, base ac420853. Primeira rodada.

- ci: 54ec6606cc91438625b6459342c790025ceee310 verde

## Achados
- A1 (recomendado) scripts/abrir-pedido-release.py:61 · "só promove com:" soa como lista completa, mas o 1c (conferir_ref) também confere os pareceres aprovados na ref e o forge-check pr da release contra a main (conferir_contra_main); trocar por "promove só se, entre outras conferências:" ou citar os dois.

## Parecer
Aprovado. Faz o que a E1.1242 pede, nem mais nem menos: a E3.1 do MODELO passa a listar os três pré-requisitos que o 1c do forge-fechar de fato exige, e só eles. Conferi cada um na fonte de `scripts/promover-homolog.py`: a retro dos erros em `conferir_retro_de_erros` (chamada em `conferir_ref` quando a versão do sha difere da homolog); `## [<v>]` presente, `## [Não publicado]` vazio e `changelog.d/` sem fragmento em `conferir_versao`; versão menor que a da homolog para em `conferir_versao`, e versão igual não é release (o texto diz "maior", correto para a release). Os itens do Entregar batem com os commits: 16a24a4f (MODELO, teste, mutantes, fragmento) e 54ec6606 (a citação da retro passa a apontar para a E2.5, que já traz o caminho, e a guarda `test_reval_delta` volta a passar).

Linha E3.1 gerada nesta cópia (`--versao 0.49.5 --depende-de release-0.49.4`) lida de ponta a ponta: o `.format` só usa `{v}`, os colchetes de `## [Não publicado]` não viram chave, e a frase sai numa linha só, sem quebra (a continuação `\` do literal). Gravação (`O_EXCL`) e validação da versão intocadas; A3 e A4 do corpo do PR seguem cobertos pelos testes que já existiam.

Guardas do diff: nenhuma linha de `if`, `raise`, `return` de erro nem `exit` muda; o comportamento novo é o texto do MODELO, e cada pré-requisito tem um mutante (M1 a M3 em `tests/mutantes/v049-modelo-release-pre-requisitos.json`), com o teste de comportamento que roda o script como subprocesso e lê o pedido gravado. O `de` de cada mutante ocorre uma vez só no arquivo.

Tamanho: 8 linhas de código em `scripts/abrir-pedido-release.py` (2 da docstring), dentro do H1. Dois commits em Conventional Commits em português; fragmento em `changelog.d/` no formato. Critério de reversão e "O que não foi verificado" no corpo do PR. A1 é recomendação: o pedido pede só os três, e os pareceres já aparecem no começo da E3.1.

Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-modelo-release-pre-requisitos-tech-lead-2`, 1 processo):
- `python3 -m unittest tests.test_abrir_pedido_release`: 13 OK em 1,5 s.
- Mutantes à mão (cada `de` trocado pelo `para` numa cópia do head, rodando o teste declarado): M1 morto (1 falha), M2 morto (4 falhas), M3 morto (1 falha).
- Teste novo contra o `scripts/abrir-pedido-release.py` da base ac420853: 7 falhas, como o PR diz.
- CI do 54ec6606 (`gh pr checks 1375`): tudo verde, fora `bateria (espera parecer)`, pendente por esperar o parecer.
