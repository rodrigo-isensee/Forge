---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-casa-das-deps
commit: bd02413a510b73888e6864191fde9836c67ba808
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049-copia-casa-das-deps (PR 1893, E1.4210)

## Parecer
Aprovado, sem achados. Li o diff inteiro de `28756934c` a `bd02413a5`.

- ci: bd02413a510b73888e6864191fde9836c67ba808 verde

afrouxamento real: não. Nenhuma guarda saiu nem mudou de condição. O destino fora da pasta das cópias segue recusado, e a conferência da espera, a do modelo e a da âncora são as mesmas. O que muda é o endereço, que passa a ser sempre o que o `deps --selar` já lia.

### Perguntas do brief
- **Toda conta do endereço passa pela função única: sim.** `casa_das_deps` (`bin/forge-copia:220`) é chamada por `do_modelo` (`:601`), `para_espera` (`:680`) e `selar` (`:1112`). A pasta das âncoras recebe a casa já calculada. A busca no arquivo não achou outra conta de dois níveis acima da cópia para as dependências, nem no código nem na documentação do cabeçalho. O atalho `scripts/jarvis:220` só olha `.forge/deps-espera` na raiz do projeto, que é o mesmo lugar.
- **O destino e a casa saem da mesma raiz: sim.** `destino_dentro` e `casa_das_deps` partem de `raiz_do_projeto` da pasta corrente, e o programa não troca de pasta entre uma e outra. A cópia aceita e a casa dela são, então, do mesmo projeto.
- **A cópia do primeiro nível não muda: sim, por leitura.** Para `<projeto>/.forge/wt/<cópia>`, a conta antiga dava `<projeto>/.forge`; para `~/.forge-contrib/wt/<cópia>`, o caminho real de `~/.forge-contrib`. A função devolve os mesmos caminhos, já resolvidos, e por isso o nome da pasta das âncoras também é o mesmo. Com `.forge` ou `.forge/wt` como link, o destino já era recusado antes. Os testes que já existiam para esse nível mudaram só na chamada de `para_espera`, que perdeu um parâmetro.
- **O mutante realinhado em `tests/mutantes/v049-copia-selar-seco-6.json` prova o mesmo: sim.** Ele desliga o ramo do projeto, e a selagem cai na pasta das cópias. Antes o texto era `[copias]`, com `copias = raiz(topo)`; agora é `[raiz(topo)]`, o mesmo valor. O teste apontado não mudou: põe a espera em `<projeto>/.forge/deps-espera` e exige a promoção. Como a função agora é comum, o mutante também desvia a cópia, mas a espera do teste é posta à mão, e a prova da selagem segue independente.

### Comparação com os desenhos
| Desenho | Resultado |
|---|---|
| `copia-leve-disco-2612.md`, seção A | sem conflito; o PR declara que este corte não cumpre sozinho a meta de 50 MB |
| `copia-leve-disco.md` | o código fica igual ao desenho: `<projeto>/.forge/deps` e, no Forge, `~/.forge-contrib/deps` |
| `copia-apaga-ao-enviar.md` | não tocado: a fila e a limpeza seguem só com o primeiro nível |
| `copia-sem-rede.md` | não tocado: origem, base de objetos e clone iguais |

### Checklist
- **Tamanho (H1).** +18 −12 em `bin/forge-copia`, um comportamento.
- **Testes.** Rodei só a classe `EmSubpasta`: 5 testes, OK, em 18,8 s. Ela cobre um e dois níveis abaixo, o primeiro nível, o Forge fora de `wt/`, link para dentro e para fora, cópia de fora e subpasta com nome de controle. Cada chamada da função e o ramo do Forge têm mutante declarado.
- **Mutação.** Os dois jobs das specs do diff estão verdes no CI. Não li o log deles: o sandbox recusou o endereço de onde o `gh` o baixa.
- **Reversão e fragmento.** O PR traz o critério de reversão e o fragmento em `changelog.d/`.

### O que não verifiquei
- Que os cinco testes falham com o programa anterior: é declaração do autor, não refeita.
- O ganho em disco num projeto real, que o PR também declara não medido.
