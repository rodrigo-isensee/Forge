---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 FORGE-TESTES-NOME-PONTUADO, volta 1 por delta (E14.560)

Gatilhos: controle do Forge (o plano dirigido de testes do `bin/forge-testes`, que decide o que roda no envio local).

- ci: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1 verde

Delta lido (`forge-check parecer delta`, intervalo `c4539e3a..13cb1bcb`): no domínio, só `bin/forge-testes` (comentário do `IMPORTA` movido para `:334`; `cita_o_nome` em `:444-452`). Fora do domínio, lidos para conferir: `tests/test_forge_testes.py:80-87`, as specs de mutantes e `tests/provas/v048-forge-testes-nome-pontuado-s1.md`. A 1ª rodada (aprovado, sem achado) fica no git em `2c088258`.

## Detalhe
Sem achado no delta. O que foi conferido:

- **O filtro cru não faz o plano pular teste:** `so_codigo` só troca caracteres não brancos de comentário e docstring por espaço (`bin/forge-testes:473-474`) e, no erro de tokenize, devolve o texto inteiro. Para a busca no texto limpo casar sem casar no cru, um caractere de palavra colado antes do nome teria de sumir; o fim de um comentário é seguido da quebra de linha (que não é trocada) e o de uma docstring é aspas; aspas e `.` seguido de identificador não surgem da troca. Logo casar no limpo implica casar no cru, e o `and` dá o mesmo resultado da função anterior.
- **Comparativo empírico (função de `c4539e3a` contra a de `13cb1bcb`, mesmo `so_codigo`):** corpus do repositório, todo módulo `tests/test_*.py` contra todo texto `tests/**/*.py`: 88 040 pares, 0 diferentes. Fuzz de 200 000 textos com nome, `.`, aspas, `"""`, `#`, CR, LF, BOM, NUL e barra: 0 diferenças de resultado.
- **Sem execução:** a mudança só reordena dois `re.search` e a chamada ao `so_codigo`; nada passa a compilar, avaliar ou importar o texto lido. O `nome` segue com `re.escape`.
- **Teste novo:** `test_texto_que_nao_cita_o_nome_nem_e_tokenizado` prova que o texto que não casa cru não chega ao `so_codigo` e que a citação em código segue contando; `tests.test_forge_testes.ModuloDeTesteNoDiff` na cópia de revisão: 11 testes OK.
- **Custo:** a sonda S1 do autor (merge-base 0,8 s, head anterior 2,3 s, head novo 0,54 s, mesma saída) põe o custo abaixo da base; o custo quadrático do `so_codigo` agora só alcança texto que já cita o nome cru.
- **Fora do delta, sem caminho:** o fuzz achou strings que fazem `tokenize` levantar `UnicodeDecodeError` ou `SystemError` (CR sozinho seguido de BOM; NUL antes de `"""`), não capturados em `bin/forge-testes:464`. É anterior ao delta e não é alcançável pelo plano: os textos vêm de `read_text`, que traduz o CR; um `tests/test_b.py` com CR e BOM gravados em bytes deu `('dirigido', ['test_a', 'test_b'])` em `planejar`, igual à base. E a falha do plano no `pre-push` cai no `|| return 1` (`.githooks/pre-push:587`), que leva à suíte completa, sem pular teste. Não é achado.
- **Comentário do `IMPORTA`:** só posição; sem efeito de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 13cb1bcb (PR #1033): `gh pr checks` rc=0, com suíte 1 a 5, bateria, catraca, instalação e teto de pulados verdes. Ferramentas: só leitura local e a biblioteca padrão; nenhuma varredura externa.
