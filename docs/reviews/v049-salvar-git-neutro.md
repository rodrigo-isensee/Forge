---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-git-neutro
commit: 6b64779827c99ceccd8a1f92630ac7e2885859eb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (o hook `salvar` não abre repositório aninhado, PR 1730)

Etapa E1.3857, sobre a entrega das E1.3676, E1.3698 e E1.3903. Lido o diff inteiro contra a base 45234fbe7: `hooks/salvar.py`, `bin/forge-testes` (+2), o teste novo, as três listas de mutantes e o fragmento do changelog.

## Achados
- A1 (recomendado) hooks/salvar.py:174 · Troca de commit do aninhado posta no índice e desfeita na pasta gera commit WIP vazio (limite declarado no PR), e a linha do `salvar.log` diz "1 arquivo(s) salvo(s)". Reproduzido. Antes era erro, também sem nada salvo. O log não deveria contar como salvo o que não entrou.
- A2 (recomendado) hooks/salvar.py:186 · Com merge ou rebase em andamento e aninhado no escopo, o hook segue sem agir, mas a linha nova só cita o aninhado, não o motivo real de nada ter sido salvo. Visto na leitura. Dizer o motivo evita diagnóstico errado.

## Parecer
Aprovado, com dois recomendados que não devolvem a entrega.

### O hook guarda o mesmo que hoje?
Sim. Comparei o `salvar.py` da develop com o do PR em 28 cenários, em repositórios de brinquedo: arquivo mudado, apagado, novo, renomeado, com modo trocado ou virado link; aninhado novo, com conteúdo mudado, com commit trocado, apagado, virado arquivo e o inverso. Em 27, o commit gravado é idêntico, inclusive nos casos em que nada é gravado. O outro é o commit vazio de A1, que não perde nem acrescenta arquivo. Em nenhum dos 28 o código novo abriu o aninhado.

Muda o aviso: quando não há o que gravar, sai uma linha no `salvar.log` no lugar do erro no `erros.log`. O PR declara isso.

### A lista de testes ficou com as três partes?
Sim. A junção com a develop teve um conflito só, em `bin/forge-testes`, e a `FORGE_CHECK` ficou com as entradas dos dois lados: `test_teto_do_registro` e as demais que vieram da develop, mais `test_salvar_git_neutro`. Contra a develop, o arquivo só ganha duas linhas e não perde nenhuma. A regra nova de `hooks/salvar.py` mantém todos os testes da regra larga de hooks e soma os dois que importam o hook.

### O teste trocado prova mesmo a guarda da conferência?
Sim. Conferi no próprio git, cinco vezes em cada caso, o `diff` que o hook usa antes do commit (`hooks/salvar.py:163`):
- aninhado novo no índice, o cenário do teste agora apontado: sem a opção, o git abre o aninhado nas cinco; com ela, em nenhuma;
- aninhado com o commit trocado, o cenário do teste anterior: não abre nem sem a opção. Por isso aquele teste não provava a guarda.

O teste novo falha pela marca da isca, não por erro de outra parte. A mudança do último commit é só esse apontamento: nenhum mutante saiu nem foi isentado.

### Há afrouxamento real?
afrouxamento real: não. Nenhuma recusa nem guarda do hook saiu: branch, escopo, cópia, configuração permitida e operação em andamento seguem iguais. O que era salvo segue salvo, e o hook passa a ler menos.

### Código e testes
- Um comportamento, dentro do teto por item. Funções curtas, com o motivo escrito onde ele não é óbvio. Código de saída diferente do esperado segue sendo erro em cada passo.
- `tests/test_salvar_git_neutro.py` no head: 14 testes, OK, rodados aqui. A isca é provada antes de cada uso, então a ausência da marca vale.
- As três listas de mutantes estão verdes no CI. Não as refiz aqui: a ferramenta recusou a rodada local por carga da máquina.

- ci: 6b64779827c99ceccd8a1f92630ac7e2885859eb verde
Run 51600577159, concluído com sucesso: suíte 1 a 10, instalação, verificações longas e mutação.
