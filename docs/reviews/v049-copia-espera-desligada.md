---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera-desligada
commit: 12034d82aaf6fe841063ec844dec9c3ae01fcb37
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-copia-espera-desligada (PR 1665, E1.3412)

## Achados
- A1 (recomendado) tests/test_forge_copia_deps.py:440 · Com a espera desligada, nenhum teste prova que a falha dela deixa o `--instalar` com rc 0 (a base provava). Hoje o caminho não roda. O PR que religar deve trazer de volta esse teste e o mutante da chamada que saiu; o critério de reversão só cita a troca do teste novo.

## Parecer
Aprovado, com um achado recomendado, que só vale para o PR que religar. Li o diff inteiro de `fdfd46634` a `12034d82a`.

### Perguntas do brief
- **A constante é a forma mais simples de religar: sim.** Numa cópia descartável, troquei só `ESPERA_AUTOMATICA` para `True` e rodei a classe `Modelo` do arquivo de testes da base: 33 testes, OK. Uma linha devolve o comportamento anterior.
- **Nada fora do código a liga: confirmado.** O nome só aparece, no código, na definição (`bin/forge-copia:661`) e na condição (`:689`). Não há leitura de ambiente, de config nem do `instalar.json`, e `para_espera` não tem outro chamador em produção.
- **Docstrings e fragmentos dizem a verdade: sim.** O cabeçalho, `do_modelo` e `para_espera` descrevem o que o código faz. Nos dois fragmentos, "a instalação da cópia ainda não a chama" e "como na 0.50.4" conferem: o `bin/forge-copia` da tag v0.50.4 não tem a espera.
- **O mutante que saiu está coberto: sim, para o comportamento de agora.** Ele provava que a instalação chama a espera, o oposto do que o PR quer. Os dois novos provam que ela não chama, pela condição (`:689`) e pelo valor (`:661`). Apliquei cada um à mão e `test_instalar_nao_cria_espera` falhou nos dois.

### Testes que passaram a chamar `para_espera` direto
As asserções sobre a espera continuam: nome aleatório, registro por último, link não seguido, esquema, disco, chave com modelo e falha sem metade. Dois ficaram mais fortes, porque agora conferem também o aviso: segunda cópia e link. O que se perdeu é a ligação com o `--instalar`:
- o rc 0 da instalação quando a espera falha (A1);
- a stack sem `modelo` (`:455`), cuja asserção passa sempre enquanto a constante estiver desligada.

Nenhuma das duas protege algo que rode hoje.

### Checklist
- **Tamanho (H1).** +11 e -5 em `bin/`, dentro do limite de 30 linhas da etapa; um comportamento.
- **Não afrouxa.** Nenhuma guarda de `para_espera`, de `do_modelo` ou do `deps --selar` mudou.
- **Testes.** À mão, `tests.test_forge_copia_deps` no head: 100 testes, OK.
- **Mutantes.** Os dois jobs `mutação (specs do diff)` do CI estão verdes; li o resultado, não o log. As outras specs da espera, que o CI deste PR não roda, ficam com o QA (E1.3414).
- **Commits.** Um commit, com a mensagem no padrão.

- ci: 12034d82aaf6fe841063ec844dec9c3ae01fcb37 verde
Do `gh pr checks 1665`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
