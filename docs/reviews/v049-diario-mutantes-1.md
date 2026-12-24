---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-1
commit: 3020e178d9dea4d5a108477b2c85843f95c11632
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 E1.3809 (PR 1718, três mutantes da rodada diária)

Lido: o diff `d7dc896a..3020e178` (3 arquivos: um teste, uma spec de mutantes e o fragmento) e o código que ele prova em `bin/forge-check`. Zero linhas de código de produto, dentro do teto por item.

afrouxamento real: não. Nada muda em `bin/`, `hooks/` nem na catraca; a asserção do teste é a mesma, e os dois mutantes declarados equivalentes seguem com os testes citados, que a ferramenta continua a rodar.

## Os dois mutantes são mesmo equivalentes?
Sim, nas duas guardas; não achei entrada que as distinga.

- **Recusa do caminho relativo (`bin/forge-check:12230`):** `real` só recebe valor em `:12229`, o texto de `os.path.realpath` ou `None`. Com `None`, `valor_de_shell_seguro` compara `str(None)` com a forma que começa em `/` ou `~` (`:11751`), não casa e devolve `None` antes de avaliar o `..` (`:11757`), que é a parte que quebraria. A mensagem de recusa é a mesma.
- **Cópia sugerida (`bin/forge-check:12358`):** `copia` é `None` sem branch (`:12357`) ou o retorno de `copia_sugerida`, que é `None` ou um caminho em texto (`:12182`, `:12191`, `:12198`, `:12204`, `:12207`). Ausente ou vazia, a condição já é falsa pela validação da forma, e os ramos seguintes (`:12360`, `:12363`, `:12367`) têm o próprio teste de `copia`.
- **Sonda própria:** 41.372 entradas na função do head (ausente, vazia e combinações de `/`, `~`, `..`, espaço, quebra de linha, byte nulo, `$`, aspas, acento e surrogate; 494 aceitas pela forma): nenhuma diferença entre a condição com e sem o teste.

O limite é o tipo: um valor que não fosse texto nem `None` mudaria a conta, e nenhum chamador o produz. O critério de reversão do PR cobre a mudança futura da função.

## A declaração usa o campo certo?
Sim. `equivalente` é o campo que `bin/forge-mutante` lê (`:200`, `:444`), com a justificativa acima do mínimo. Manter `testes` é a forma mais forte: o mutante roda, e se um teste o matar a declaração sai inválida. O CI rodou assim: os dois saíram `equivalente` e os outros seis da spec morreram.

O texto novo de `guarda` diz o que o código faz: o teste de ausente só deixa explícita uma recusa que a validação da forma já garante. O antigo dizia que o gerador quebraria, o que é falso.

## A prova manual do mutante do arquivo sem frontmatter basta?
Basta. A spec dele (`tests/mutantes/v0457-escopo-ponto-4.json`) não está no diff e não roda no CI deste PR; aqui o `bin/forge-mutante` também recusou por carga da máquina. Refiz a prova numa cópia do head no scratchpad, com a troca exata da spec em `bin/forge-check:3806`:

| Teste | Código | Resultado |
|---|---|---|
| novo | do head | passa |
| novo | com o mutante | cai, `AttributeError` em `bin/forge-check:3807`, a linha que a guarda protege |
| antigo (da base) | com o mutante | passa: era o sobrevivente |

A causa confere: a busca só lê o arquivo que cita o sha revisado (`:3793`, `:3804`), e a nota antiga não o citava. A rodada oficial fica para a conferência diária que sortear a spec; não é condição do merge.

## Checklist
- Teste novo determinístico, com o motivo da citação do sha na docstring.
- Fragmento em `changelog.d/`, sem tocar no `CHANGELOG.md`; mensagens de commit no padrão.
- Rodados aqui no head: o teste mudado e o módulo do gerador do brief, 17 testes, OK.
- Suíte inteira não rodada aqui: vale o CI.

## Parecer
Aprovado, sem achados.

- ci: 3020e178d9dea4d5a108477b2c85843f95c11632 verde
