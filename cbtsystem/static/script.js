let current = 1

let total = document.querySelectorAll(".question-block").length

function showQuestion(n){

document.querySelectorAll(".question-block").forEach(q=>{
q.style.display="none"
})

document.getElementById("q"+n).style.display="block"

}

function nextQuestion(){

if(current < total){
current++
showQuestion(current)
}

}

function prevQuestion(){

if(current > 1){
current--
showQuestion(current)
}

}

let time = 180*60

function timer(){

let m = Math.floor(time/60)
let s = time%60

document.getElementById("timer").innerHTML = m+":"+s

time--

if(time<=0){
document.getElementById("examForm").submit()
}

}

setInterval(timer,1000)
function showSubject(subject){

var subjects = document.getElementsByClassName("subject");

for(var i=0;i<subjects.length;i++){
subjects[i].style.display="none";
}

document.getElementById(subject).style.display="block";

}
<script>

document.addEventListener("keydown", function(e){

if (e.key === "F5") {
e.preventDefault();
alert("Page refresh is disabled during the exam.");
}

if (e.ctrlKey && e.key === "r") {
e.preventDefault();
alert("Refresh is disabled.");
}

});

</script>

<script>

document.addEventListener("visibilitychange", function(){

if(document.hidden){

alert("Warning: Do not switch tabs during the exam!");

}

});

</script>

<script>

let time = 180 * 60

function startTimer(){

setInterval(function(){

let minutes = Math.floor(time / 60)
let seconds = time % 60

document.getElementById("timer").innerHTML =
minutes + ":" + seconds

time--

if(time <= 0){

alert("Time is up! Submitting exam.")

document.getElementById("examForm").submit()

}

},1000)

}

startTimer()

</script>