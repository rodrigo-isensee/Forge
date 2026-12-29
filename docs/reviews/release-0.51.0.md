---
tipo: review
contrato: 1
pedido: release-0.51.0
branch: melhoria/release-0.51.0
commit: 1dff868d24aa99bd8509ee61fae140e1175b72ad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: leva da 0.51.0 contra a main (release-0.51.0 E2.1)

Lido o diff de `bin/`, `hooks/`, `skills/` e `.github/` de origin/main (8be86ac2140615c58bacd23607089677ea959349) até o `commit:`, a marca, o corpo do PR 1905 e os testes que a catraca aponta. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Achados
- A1 (recomendado) bin/forge-copia:1816 · Pela leitura, fora do root a limpeza automática não solta cópia enquanto houver processo de outro usuário à vista, que é o normal; o corpo diz "comum". Nada se perde, mas o disco cresce até alguém limpar à mão. Mesmo ponto do A2 do devops.
- A2 (recomendado) skills/esperar-estado/SKILL.md:16 · A regra 6 manda lançar o `forge-vigiar-ci` e só explica o `fim=erro`. A saída nova `fim=incerto` (4) está só no `envio-longo.md`. Citar nela que o 4 nunca é verde.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza ou perca dado.

### Como os PRs se juntam
- **Cópias (#1836, #1893, #1895):** a conferência de uso entra depois das outras e só segura mais, antes e depois do rename. A sobra de git interrompido passou a usar a mesma leitura do `/proc`, com a mesma decisão de antes. A união de blocos roda com a cópia já criada, abre os arquivos só para leitura e não muda o código de saída. A casa das dependências sai agora da mesma função na criação e no `deps --selar`; para a cópia direto na pasta das cópias, o caminho é o de antes.
- **Publicar parecer (#1890, #1901):** as duas recusas vêm antes de gravar qualquer coisa, primeiro a de termos e depois a do veredito trocado. A de termos só vale no repositório do Forge. Reprovar não espera a leitura do veredito anterior.
- **Catraca, fechamento e vigia (#1845, #1889, #1840):** a rodada superada sai com outro nome, que não cobre o check exigido. O fechamento segue pedindo a `catraca` verde, e na promoção só a da rodada do próprio PR. O vigia espera a rodada nova e, se ela não nasce, sai incerto.
- **`forge-check` (#1841, #1892, #1901):** trechos separados. O filtro do #1841 só tira candidatas, então não faz nenhuma entrega passar a valer.
- **Abrir PR (#1898) e mapa de testes (#1896):** o hook segue a política que o `gh pr create` já tinha. O mapa só ganhou módulos.
- **Mutação (#1894, #1899) e git herdado nos testes (#1846):** trechos separados. Nenhum faz um mutante contar como morto a mais.

### Marca
- Contra a develop em 6430cd18101d921b9ab09cd61565849a8c3fcd59 mudam só o `CHANGELOG.md`, as duas `plugin.json` e os 20 fragmentos apagados. Nenhuma linha de código.
- As 21 entradas dos fragmentos estão na seção 0.51.0 (comparadas por script). Só três mudaram de texto, as que o corpo diz (#1836, #1889 e #1900), e o resto do `CHANGELOG.md` é igual.

### Corpo do PR 1905
- Os 20 PRs do corpo são os 20 merges do git. Os rótulos conferem com os do GitHub.
- As cinco violações e os seis testes são os que a catraca dá aqui, cada um com o PR certo.
- As 630 linhas do `teto:` conferem.
- O #1844 está declarado certo: o que deixa de reprovar, a falta do rótulo, o que os três pareceres dizem e a palavra do dono ainda esperada. Aqui ele não conta como aceito nem como falta.

## Regras afrouxadas da versão
- afrouxamento real: sim, por um PR (#1844), só num teste; nenhum hook, prazo ou recusa em uso fica mais fraco por ele

| PR | O que afrouxa | Ordem do dono | Rótulo no PR | Confere com o diff |
|---|---|---|---|---|
| #1844 | o teste de orçamento de CPU dos hooks deixa de reprovar a decisão com custo fixo ou linear entre 3 e 8 s, e um custo quadrático pequeno em textos de mil palavras | aguarda a palavra do dono | não | sim: teto de 8 s e crescimento menor que 3 vezes, com testes que reprovam acima disso |

**Algum PR sem rótulo afrouxa, além do #1844?** Não. Sem rótulo: #1836, #1837, #1840, #1843, #1844, #1846, #1891, #1893, #1894, #1896 e #1899. O #1896 é o único outro que a catraca acusa, e a lista esperada dele só cresceu.

**Com rótulo e sem afrouxar:** #1841, #1845, #1889, #1890, #1892, #1895, #1898, #1900 e #1901. O #1845 tira um vermelho, mas a rodada superada nunca emite o check exigido. O #1890 aceita espaço sobrando no cabeçalho do parecer, como o `forge-check` já aceitava.

### As cinco violações da catraca contra a main
`tests/catraca.py --modo regras --base origin/main`, rodada aqui: rc 1, cinco, todas `R-CONFORMIDADE`. Por isso o PR para a homolog e o da main precisam do rótulo do dono.
- `.github/workflows/catraca.yml`: #1845.
- `bin/forge-check`: #1841, #1892 e #1901.
- `bin/forge_pareceres.py`: #1890.
- `hooks/conformidade.py`: #1898.
- `tests/test_testes_tocados.py`, um teste: #1896.

### Os seis testes com valor esperado trocado
Todos com motivo, e a proteção segue exigida em cada um:
- #1836 (1): a função devolve o motivo; a leitura negada segue contando como em uso.
- #1837 (3): o auxiliar espera o cabeçalho inteiro gravado, mais estrito.
- #1840 (1): o verde passou a dizer que a proteção não foi lida; o código segue 0.
- #1896 (1): dois módulos a mais na lista.

### Testes e CI
- ci: 1dff868d24aa99bd8509ee61fae140e1175b72ad verde
  Run 52363000286: suíte 10/10, instalação, mutação, passos e verificações longas em pass; catraca contra a develop em pass (run 52363000252).
- Os 61 pareceres que a leva traz (review, QA, segurança e devops) estão aprovados.
- Não verificado: suíte e mutação à mão (máquina carregada), a limpeza como usuário sem root (o A1 vem da leitura), sondas à mão do conjunto, e `forge atualizar` e `forge voltar-versao` de ponta a ponta.
