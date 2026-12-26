---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, limpeza sem merge aponta a marca do clone (E900.489, PR 1819)

Aprovado, com dois recomendados. A mudança não apaga nada a mais e não abre execução de comando. Os dois achados são sobre a linha sugerida, que em dois casos ainda não mostra tudo o que se perderia.

Gatilhos: nenhum da lista da R-SEGURANCA; parecer pedido pelo brief (E900.502), por ser caminho que apaga cópia de trabalho.

- ci: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9 verde

## Achados
- A1 (recomendado) bin/forge-fechar:1367 · clone com marca e também arquivo novo: a pendência traz só o `ls-files -v`, que não lista o arquivo novo; antes saía o `status`, que o lista. Com marca, imprimir as duas conferências (mesmo achado do review)
- A2 (recomendado) bin/forge-fechar:1365 · clone preso só por arquivo ignorado: o `status` sugerido sai sem `--ignored` e volta limpo (reproduzido); já era assim antes do PR. Passar `--ignored`, como o `limpar_clones` faz

## Sondas

## Detalhe dos achados
- **A1.** Reproduzido: com a marca em `a` e um arquivo `novo`, o comando colado lista `S a` e não cita `novo`. Caminho: quem fecha o item resolve a marca, dá a cópia por conferida e a apaga à mão, perdendo o arquivo novo. Severidade baixa: a ferramenta não apaga, e o erro do `forge-copia` na mesma saída diz "tem mudança ou arquivo novo (ou ignorado)". Esforço P. Dono: autor do PR.
- **A2.** Reproduzido: com um único arquivo ignorado (caso típico de configuração local ou credencial), o comando colado devolve só a linha da branch. Caminho e severidade iguais aos de A1, com o mesmo aviso no erro. O caminho com merge já usa `--ignored` (`status_sugerido "$d" --ignored`, em `limpar_clones`). Esforço P. Dono: autor do PR.

## O que o brief pediu para conferir
1. **Índice ilegível ou adulterado.** Com o índice trocado por lixo, a cópia fica, o código é 3 e a pendência é o `ls-files -v`, com o aviso de que o índice não se lê. Sem o arquivo de índice, a cópia fica e sai o `status`. Com o fim do índice cortado em 10 bytes, num clone sem mudança, o git ainda o leu e o `forge-copia` apagou a cópia; essa decisão é dele e o PR não a toca.
2. **Nome de pasta hostil.** Com substituição de comando, crase, aspas, `;`, `&`, quebra de linha e sequência de controle do terminal, a linha sugerida sai escapada (`conferencia`, `bin/forge-fechar:955`). Colada no terminal, ela só leu o índice da pasta certa, e nenhum comando embutido no nome rodou. O nome cru ainda aparece no texto do aviso do erro, que já existia e não é linha de comando.
3. **Configuração hostil no clone.** Com filtro e fsmonitor definidos na configuração da cópia, nem o script nem a linha colada rodaram os programas.
4. **Nada a mais é apagado.** A única chamada que apaga segue sendo o `forge-copia limpar`, com os mesmos argumentos (`bin/forge-fechar:1362`). O código novo só roda depois da recusa dele, lê o índice e escolhe o texto.

**afrouxamento real: não.** Nenhuma recusa saiu. A troca na spec de mutação anterior só acompanha o texto novo da linha, com a mesma guarda e o mesmo teste.

## Provas
- Sete sondas em clones temporários do ambiente de teste, com as linhas sugeridas de quatro delas coladas num shell: resultados descritos acima.
- `tests.test_fechar_sem_merge_marcado`: 4 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e os testes do diff. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.
