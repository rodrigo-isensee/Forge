---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: f7a0c4480c453b534e23ad85300705b478d65ea5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

## Parecer
Aprovado (E1.2077, PR 1470, revalidação da volta 1). Delta lido: `forge-check parecer delta` de 858b1d66..f7a0c448, domínio `bin/forge_erros.py`, `changelog.d/v049-erros-aviso-bytes-reais.md`, `tests/mutantes/v048-forge-erros.json`, `tests/mutantes/v049-erros-aviso-bytes-reais.json`, `tests/mutantes/v049-erros-aviso-tamanho.json`, `tests/mutantes/v051.json` e `tests/test_forge_erros.py`.

O A1 da 1.ª rodada (2.º `stat` pelo caminho depois da leitura) está resolvido. `bin/forge_erros.py` ganha `ler_bytes`, com o mesmo descritor de antes (`O_NOFOLLOW`, `fstat`, teto). O `ler` passa a decodificar o que `ler_bytes` devolve, e `erros_dos_pedidos` mede o aviso por `len(dados)`, os bytes lidos (linha 83). Como não há 2.º acesso ao caminho, a janela some: nada de `FileNotFoundError`, de link seguido ou de tamanho medido em outro momento. Os demais chamadores de `ler` (linhas 103, 151, 240, 271, 307 e 309) recebem o mesmo texto de antes.

As sondas S1, S2 e S3 viraram testes de comportamento em `AvisoDeTamanho` (`test_pedido_apagado_depois_de_ler_nao_levanta`, `test_pedido_trocado_por_link_depois_de_ler_nao_avisa` e `test_pedido_regravado_maior_depois_de_ler_nao_avisa`), mais os casos de arquivo vazio e de arquivo ausente na abertura. O mutante que volta `bin/forge_erros.py:83` ao `arq.stat().st_size` morre por esses testes. O de/para das specs antigas (`tests/mutantes/v048-forge-erros.json`, `tests/mutantes/v049-erros-aviso-tamanho.json` e `tests/mutantes/v051.json`) acompanha as linhas novas.

Mutação: rodei `bin/forge-mutante` no clone em f7a0c448, sem recusa. Todos os mutantes declarados morreram: os 4 de `tests/mutantes/v049-erros-aviso-bytes-reais.json`, o de `tests/mutantes/v049-erros-aviso-tamanho.json`, os 3 de `tests/mutantes/v051.json` e os 8 de `tests/mutantes/v048-forge-erros.json`. Os de `bin/forge_erros.py:47` e `:79` morrem por erro do teste sob o mutante, porque o `None` chega ao `decode`. As guardas mudadas no delta (`bin/forge_erros.py:47`, `:61`, `:79` e `:83`) têm mutante declarado.

Tamanho: o delta soma umas 8 linhas de código em `bin/forge_erros.py` e muda um comportamento só, dentro do H1. O fragmento do changelog foi atualizado. `R-NEUTRO`: nada a apontar.

- ci: f7a0c4480c453b534e23ad85300705b478d65ea5 verde
run 49290252429 (CI) concluído no commit, com todos os jobs em success ou skipped; Catraca 49290252241 em success.
- suíte: rc=0 módulos=tests.test_forge_erros
70 testes OK numa cópia de f7a0c448 por `git archive` (fora de repositório git). No clone, `Armadilhas.test_git_que_falha_ou_quadro_ausente_devolvem_vazio` falha: o teste lê o git do clone e está fora do delta. A base baadf75e passa do mesmo jeito fora do git, e o CI do head está verde.
