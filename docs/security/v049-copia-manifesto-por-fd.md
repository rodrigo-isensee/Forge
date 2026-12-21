---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-manifesto-por-fd
commit: 73680e8e49fded8ed1794de2567a7ccdc4cbb79d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1632, P2a da cópia leve, manifesto por fd)

Etapa E1.3184. Base `e21105d0`, head `73680e8e`: `bin/forge-copia` (`abrir_regular`, `conteudo`, `resumo`, `manifesto`), teste `tests/test_forge_copia_deps.py` (classe `ManifestoPorFd`), arquivo de mutantes `tests/mutantes/v049-copia-manifesto-por-fd.json` e fragmento de changelog.

## Gatilhos
Gatilhos: controle do Forge que lê árvore gravável pelo agente (manifesto conferido contra a âncora), fronteira do sandbox (leitura fora dele sem pendurar).

## Ataque P2.5 (docs/kanban/ataques-copia-leve-l6a-2112.md)
- **FIFO no lugar do arquivo e FIFO trocada entre o stat e o open: fechado.** `bin/forge-copia:337-343` abre com nofollow e não bloqueante e confere `S_ISREG` no `fstat` do próprio fd; `conteudo` (`:346-353`) e `resumo` (`:356-362`) passam por ele. Testes `test_fifo_no_lugar_do_arquivo_e_recusada_sem_pendurar` e `test_fifo_trocada_entre_o_lstat_e_o_open_e_recusada` (processo filho com teto de 10 s); o arquivo de mutantes cobre a retirada do `fstat`, da recusa e do não bloqueante, verde no CI.
- **Sem corrida nova entre o open e o fstat:** o `fstat` é do fd aberto, não do caminho; não há janela. A sobra de metadados (tamanho e mtime do `stat` anterior ao open, hash do conteúdo do fd) não dá aceite falso: o hash vem do que foi lido, então o conteúdo alterado nunca casa com a âncora.
- **Link:** a raiz abre com `SEM_LINK` (`:1135`, diretório e nofollow) e cada subpasta pelo fd da de cima (`:411-413`, `:426-429`); o stat e o readlink usam o fd da pasta sem seguir link (`:423-425`). O caso que a base tinha aberto (subpasta trocada por link entre a listagem e a descida, que a varredura antiga seguia) agora recusa a descida. Testes `test_raiz_que_e_link_nao_e_seguida` e `test_subpasta_trocada_por_link_depois_do_lstat_nao_e_seguida`.
- **Subpasta que não abre segue de fora, como antes:** o erro da descida é suprimido (`:428-429`), como o `onerror` ausente da varredura antiga; a entrada da pasta fica na lista e os filhos somem, então a lista não bate com a âncora que os tem. Se o `listdir` falha depois do open, o fd fica na pilha com iterador vazio e é fechado no laço ou no `finally` (`:434-436`): sem vazamento de fd.
- **Corpus de legítimos:** `test_mesma_lista_de_saida_que_o_os_walk` (8 entradas: link relativo, link absoluto solto, arquivo de 1 MiB + 3, modo executável, pastas aninhadas) prova a mesma lista de saída da base.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Sondas de conferência (não provam bloqueante), na pasta de rascunho da sessão: `conteudo` sobre uma FIFO com a base (`e21105d0`) pendurou até o `timeout 5` (rc 124); com o head, recusou na hora com "tipo de arquivo inesperado"; `manifesto` da pasta com a FIFO recusou no head; a mesma árvore legítima deu lista idêntica na base e no head.

Observação sem caminho de ataque (não é achado): a pilha guarda um fd por nível; árvore muito funda esgota o limite de fds, a descida é suprimida e a lista não bate (falha fechada). Para a âncora também omitir o trecho, a árvore funda teria de existir antes do manifesto, que é o risco já aceito da D2.

## Riscos aceitos e ferramentas
Nenhum risco novo aceito; a escrita antes do manifesto segue o risco aceito da D2. Suíte inteira pelo CI do PR 1632 no head (`suíte` 1 a 10, mutação das specs do diff, instalação, verificações longas: verdes); localmente só `tests.test_forge_copia_deps` (29 testes, OK). Ferramentas: leitura estática e sondas locais na pasta de rascunho; sem varredura de segredo necessária (o diff não toca configuração nem credencial).
